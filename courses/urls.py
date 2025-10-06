from django.urls import path
from .views import (
    CourseListCreateView, CourseRetrieveUpdateDestroyView,
    LessonListCreateView, LessonRetrieveView
)

urlpatterns = [
    path("courses/", CourseListCreateView.as_view(), name="course-list"),
    path("courses/<slug:slug>/", CourseRetrieveUpdateDestroyView.as_view(), name="course-detail"),
    path("courses/<slug:course_slug>/lessons/", LessonListCreateView.as_view(), name="lesson-list"),
    path("courses/<slug:course_slug>/lessons/<int:pk>/", LessonRetrieveView.as_view(), name="lesson-detail"),
]
