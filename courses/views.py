from rest_framework import generics, permissions, filters
from .models import Course, Lesson
from .serializers import CourseListSerializer, CourseDetailSerializer, LessonSerializer
from commerce.permissions import HasCourseAccessOrPreview
from django_filters.rest_framework import DjangoFilterBackend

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

class CourseRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    lookup_field = "slug"
    queryset = Course.objects.all()
    permission_classes = [permissions.AllowAny]
    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH", "DELETE"):
            self.permission_classes = [permissions.IsAdminUser]
        return CourseDetailSerializer

class LessonListCreateView(generics.ListCreateAPIView):
    serializer_class = LessonSerializer
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ["order"]

    def get_queryset(self):
        course_slug = self.kwargs["course_slug"]
        qs = Lesson.objects.filter(course__slug=course_slug)
        # protect content for non-buyers: only previews unless they own access
        if not HasCourseAccessOrPreview.user_has_access(self.request.user, course_slug):
            qs = qs.filter(is_preview=True)
        return qs

    def get_permissions(self):
        if self.request.method == "POST":
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny]

    def perform_create(self, serializer):
        from .models import Course
        course = generics.get_object_or_404(Course, slug=self.kwargs["course_slug"])
        serializer.save(course=course)

class LessonRetrieveView(generics.RetrieveAPIView):
    serializer_class = LessonSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, HasCourseAccessOrPreview]

    def get_queryset(self):
        # Only fetch lessons for the course slug
        course_slug = self.kwargs["course_slug"]
        return Lesson.objects.filter(module__course__slug=course_slug)
