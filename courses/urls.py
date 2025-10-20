from django.urls import path
from .views import (
    CourseListCreateView, CourseRetrieveView,
    LessonRetrieveView, LessonVideoStream, CourseLearnView, ProfessorListView, UserPurchasedCoursesView,
    LessonProgressToggleView, UserCourseProgressView
)

urlpatterns = [
    path("courses/", CourseListCreateView.as_view(), name="course-list"),
    path("courses/<slug:slug>/", CourseRetrieveView.as_view(), name="course-detail"),
    path("courses/<slug:slug>/learn/", CourseLearnView.as_view(), name="course-learn"),
    path("courses/<slug:course_slug>/lessons/<int:pk>/", LessonRetrieveView.as_view(), name="lesson-detail"),
    path("instructors/", ProfessorListView.as_view(), name="professor-list"),
    path("lessons/<int:lesson_id>/progress/", LessonProgressToggleView.as_view(), name="lesson-progress-toggle"),
    path("courses/<int:course_id>/progress/", UserCourseProgressView.as_view(), name="lesson-progress-toggle"),
    path("my-courses/", UserPurchasedCoursesView.as_view(), name="user-purchased-courses"),
    path(
        "courses/<slug:course_slug>/lessons/<int:lesson_id>/stream/",
        LessonVideoStream.as_view(),
        name="lesson-stream",
    ),
]
