from rest_framework import generics, permissions
from .serializers import SignupSerializer, ProfileSerializer
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework import status


class SignupView(generics.CreateAPIView):
    serializer_class = SignupSerializer
    permission_classes = [permissions.AllowAny]

    def perform_create(self, serializer):
        # save user and keep a reference
        self.user = serializer.save()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)

        token, _ = Token.objects.get_or_create(user=self.user)

        headers = self.get_success_headers(serializer.data)
        return Response(
            {
                "user": serializer.data,
                "token": token.key,
            },
            status=status.HTTP_201_CREATED,
            headers=headers,
        )


class EmailLoginView(ObtainAuthToken):
    def post(self, request, *args, **kwargs):
        email = request.data.get("email")
        password = request.data.get("password")

        if not email or not password:
            return Response({"error": "Email and password required"}, status=status.HTTP_400_BAD_REQUEST)

        from django.contrib.auth import authenticate
        user = authenticate(request, email=email, password=password)
        if not user:
            return Response({"error": "Invalid credentials"}, status=status.HTTP_400_BAD_REQUEST)

        token, _ = Token.objects.get_or_create(user=user)
        response = Response({"token": token.key})  # You can keep this if you also want to use token manually
        # ✅ Set token as a secure cookie
        response.set_cookie(
            key="token",
            value=token.key,
            httponly=True,  # JS can't read it — safer
            secure=False,  # Change to True in production (requires HTTPS)
            samesite="Lax",  # Allows same-site requests (safe default)
            path="/",  # Available to your entire app
            max_age=60 * 60 * 24 * 7,  # 1 week
        )
        return response


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        # ensure users can only access their own profile
        return self.request.user.profile
