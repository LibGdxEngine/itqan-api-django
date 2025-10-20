from rest_framework import permissions
from .models import Purchase
from courses.models import Course

class HasCourseAccessOrPreview(permissions.BasePermission):
    """
    Allows access to course content if:
    - user has an active purchase (lifetime or non-expired rental), OR
    - the lesson is marked as preview (handled by view queryset filter)
    """

    message = "You do not have access to this course. Purchase required."

    def has_object_permission(self, request, view, obj):
        # obj is a Lesson instance
        user = request.user
        course = obj.module.course

        # preview lessons are allowed
        if obj.is_preview:
            return True

        # check purchases
        active = Purchase.objects.filter(user=user, course=course).all()
        return any(p.is_active for p in active)

    def has_permission(self, request, view):
        # views use helper and queryset filtering; object-level checks handled in views
        return True
