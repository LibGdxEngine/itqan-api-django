from rest_framework import permissions
from commerce.models import Purchase

class HasCourseAccessOrPreview(permissions.BasePermission):
    """
    Allow access if lesson is marked as preview OR
    user has purchased the course.
    """

    def has_object_permission(self, request, view, obj):
        # obj = Lesson instance
        if obj.is_preview:
            return True

        if not request.user.is_authenticated:
            return False

        return Purchase.objects.filter(
            user=request.user,
            course=obj.module.course,
            is_active=True
        ).exists()
