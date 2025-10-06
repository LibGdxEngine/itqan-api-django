from django.urls import path
from .views import SignupView, EmailLoginView, ProfileView

urlpatterns = [
    path("signup/", SignupView.as_view(), name="signup"),
    path("login/", EmailLoginView.as_view(), name="login"),
    path("profile/", ProfileView.as_view(), name="profile"),
]
