from django.db.models import Prefetch
from rest_framework import generics, permissions, filters, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from commerce.models import Purchase
from commerce.serializers import PurchaseSerializer, CourseSerializer
from .models import Course, Lesson, Module, Professor, LessonProgress
from .serializers import CourseListSerializer, CourseCatalogSerializer, \
    CourseLearnSerializer, LessonPublicSerializer, ProfessorSerializer
from commerce.permissions import HasCourseAccessOrPreview
from django_filters.rest_framework import DjangoFilterBackend
import os
from django.http import StreamingHttpResponse, FileResponse, Http404
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from .permissions import HasCourseAccessOrPreview


class CourseListCreateView(generics.ListCreateAPIView):
    queryset = Course.objects.filter(is_published=True)
    serializer_class = CourseListSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter, DjangoFilterBackend]
    search_fields = ["title", "description"]
    ordering_fields = ["created_at", "price"]
    filterset_fields = ["price"]

    def get_permissions(self):
        if self.request.method == "POST":
            return [permissions.IsAdminUser()]
        return super().get_permissions()

    def perform_create(self, serializer):
        return serializer.save()  # Admin creates courses via API if desired


class CourseRetrieveView(generics.RetrieveAPIView):
    lookup_field = "slug"
    permission_classes = [permissions.AllowAny]
    serializer_class = CourseCatalogSerializer

    def get_queryset(self):
        return (
            Course.objects.all()
            .prefetch_related(
                Prefetch(
                    "modules",
                    queryset=Module.objects.order_by("order").prefetch_related(
                        Prefetch("lessons", queryset=Lesson.objects.order_by("order"))
                    ),
                ),
                "professors",
                "faqs",
            )
        )

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        course = self.get_object()
        user = self.request.user
        has_access = False
        if user.is_authenticated:
            has_access = Purchase.objects.filter(course=course, user=user).exists()
        ctx["user_has_access"] = has_access
        return ctx


class CourseLearnView(generics.RetrieveAPIView):
    """
    Returns the *full outline* for the /learn page.
    Lessons include unlocked fields if the user owns the course,
    otherwise only previews show content/video_url.
    """
    lookup_field = "slug"
    permission_classes = [AllowAny]  # previews OK for guests
    serializer_class = CourseLearnSerializer

    def get_queryset(self):
        return (
            Course.objects.all()
            .prefetch_related(
                Prefetch(
                    "modules",
                    queryset=Module.objects.order_by("order").prefetch_related(
                        Prefetch("lessons", queryset=Lesson.objects.order_by("order"))
                    ),
                ),
                "professors",
            )
        )

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        course = self.get_object()
        user = self.request.user
        has_access = False
        if user.is_authenticated:
            has_access = Purchase.objects.filter(course=course, user=user).exists()
        ctx["user_has_access"] = has_access
        return ctx


class LessonRetrieveView(generics.RetrieveAPIView):
    serializer_class = LessonPublicSerializer
    permission_classes = [HasCourseAccessOrPreview]

    def get_queryset(self):
        # Only fetch lessons for the course slug
        course_slug = self.kwargs["course_slug"]
        return Lesson.objects.filter(module__course__slug=course_slug)


class LessonVideoStream(APIView):
    permission_classes = [HasCourseAccessOrPreview]

    def get(self, request, course_slug, lesson_id):
        lesson = get_object_or_404(
            Lesson, id=lesson_id, module__course__slug=course_slug
        )
        self.check_object_permissions(request, lesson)

        file_path = lesson.video_file.path
        if not os.path.exists(file_path):
            raise Http404("Video not found")

        file_size = os.path.getsize(file_path)
        content_type = "video/mp4"
        range_header = request.headers.get("Range")

        if range_header:
            # Example: "Range: bytes=1000-"
            byte_range = range_header.replace("bytes=", "").split("-")
            start = int(byte_range[0]) if byte_range[0] else 0
            end = int(byte_range[1]) if len(byte_range) > 1 and byte_range[1] else file_size - 1
            length = end - start + 1

            def stream():
                with open(file_path, "rb") as f:
                    f.seek(start)
                    remaining = length
                    while remaining > 0:
                        chunk = f.read(min(8192, remaining))
                        if not chunk:
                            break
                        remaining -= len(chunk)
                        yield chunk

            resp = StreamingHttpResponse(stream(), status=206, content_type=content_type)
            resp["Content-Range"] = f"bytes {start}-{end}/{file_size}"
            resp["Content-Length"] = str(length)
            resp["Accept-Ranges"] = "bytes"
            return resp

        # Fallback if no Range header (e.g. some players probing metadata)
        response = FileResponse(open(file_path, "rb"), content_type=content_type)
        response["Content-Length"] = str(file_size)
        response["Accept-Ranges"] = "bytes"
        return response


class ProfessorListView(APIView):
    def get(self, request, *args, **kwargs):
        professors = Professor.objects.all().order_by("name")
        serializer = ProfessorSerializer(professors, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class UserPurchasedCoursesView(generics.ListAPIView):
    serializer_class = PurchaseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Return all purchases for the current logged-in user
        return Purchase.objects.filter(user=self.request.user, course__is_published=True)


class LessonProgressToggleView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, lesson_id):
        try:
            lesson = Lesson.objects.get(id=lesson_id)
        except Lesson.DoesNotExist:
            return Response({"error": "Lesson not found"}, status=status.HTTP_404_NOT_FOUND)

        progress, created = LessonProgress.objects.get_or_create(user=request.user, lesson=lesson)

        if progress.is_completed:
            progress.is_completed = False
            progress.completed_at = None
            progress.save()
            return Response({"message": "Progress undone", "completed": False})

        progress.mark_complete()
        return Response({"message": "Lesson marked complete", "completed": True})


class UserCourseProgressView(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CourseSerializer

    def get(self, request, course_id):
        try:
            course = Course.objects.get(id=course_id)
        except Course.DoesNotExist:
            return Response({"error": "Course not found"}, status=404)

        progress = course.get_user_progress(request.user)
        return Response({"course": course.title, "progress": progress})
