# accounts/views.py
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.core.mail import send_mail
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample
from common.errors.schema import login_error_response

from .models import User
from .serializers import (
    SignupSerializer, LoginSerializer, UserSerializer,
    MagicLinkSerializer, MagicLinkVerifySerializer, VerificationCodeSerializer
)


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {'refresh': str(refresh), 'access': str(refresh.access_token)}


class SignupView(generics.CreateAPIView):
    """
    Register a new user with username, email, and password.
    """
    serializer_class = SignupSerializer
    permission_classes = [AllowAny]

    @extend_schema(
        summary="Sign up",
        description="Register a new user with username, email, and password.",
        request=SignupSerializer,
        responses={201: UserSerializer},
        examples=[
            OpenApiExample(
                "Signup example",
                value={
                    "username": "john_doe",
                    "email": "john@example.com",
                    "password": "strongpassword123"
                }
            )
        ]
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class LoginView(APIView):
    """
    Log in using email/username and password.
    """
    permission_classes = [AllowAny]

    @extend_schema(
        summary="Login",
        description="Authenticate using email/username and password. Returns user info and JWT tokens.",
        request=LoginSerializer,
        responses={
            200: OpenApiExample(
                "Login response",
                value={
                    "user": {"id": 1, "username": "john_doe", "email": "john@example.com"},
                    "tokens": {"refresh": "jwt_refresh_token", "access": "jwt_access_token"}
                }
            ),
            400: login_error_response
        }
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        return Response({
            'user': UserSerializer(user).data,
            'tokens': get_tokens_for_user(user)
        })


class MagicLinkRequestView(APIView):
    """
    Request a magic login link.
    """
    permission_classes = [AllowAny]

    @extend_schema(
        summary="Request Magic Link",
        description="Sends a one-time magic login link to the provided email.",
        request=MagicLinkSerializer,
        responses={200: OpenApiExample("Magic Link Sent", value={"message": "Magic link sent"})}
    )
    def post(self, request):
        serializer = MagicLinkSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data['email']
        user = get_object_or_404(User, email=email)
        token = user.generate_magic_link()
        # send email
        link = f"{request.build_absolute_uri('/magic-login/')}?token={token}"
        send_mail("Your Magic Login Link", f"Click to login: {link}", "noreply@example.com", [email])
        return Response({"message": "Magic link sent"})


class MagicLinkVerifyView(APIView):
    """
    Verify a magic link token and log the user in.
    """
    permission_classes = [AllowAny]

    @extend_schema(
        summary="Verify Magic Link",
        description="Verifies a magic link token. Returns user info and JWT tokens if valid.",
        request=MagicLinkVerifySerializer,
        responses={
            200: OpenApiExample(
                "Magic Link Verified",
                value={
                    "user": {"id": 1, "username": "john_doe", "email": "john@example.com"},
                    "tokens": {"refresh": "jwt_refresh_token", "access": "jwt_access_token"}
                }
            )
        }
    )
    def post(self, request):
        serializer = MagicLinkVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token = serializer.validated_data['token']
        user = get_object_or_404(User, magic_link_token=token)
        if user.magic_link_expiry < timezone.now():
            return Response({"error": "Token expired"}, status=status.HTTP_400_BAD_REQUEST)
        user.magic_link_token = None
        user.magic_link_expiry = None
        user.save()
        return Response({
            'user': UserSerializer(user).data,
            'tokens': get_tokens_for_user(user)
        })


class VerificationCodeView(APIView):
    """
    Verify an emailed code and log in.
    """
    permission_classes = [AllowAny]

    @extend_schema(
        summary="Verify Code",
        description="Verify a one-time verification code sent to a user's email. Returns user info and JWT tokens.",
        request=VerificationCodeSerializer,
        responses={
            200: OpenApiExample(
                "Verification Code Verified",
                value={
                    "user": {"id": 1, "username": "john_doe", "email": "john@example.com"},
                    "tokens": {"refresh": "jwt_refresh_token", "access": "jwt_access_token"}
                }
            )
        }
    )
    def post(self, request):
        serializer = VerificationCodeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = get_object_or_404(User, email=serializer.validated_data['email'])
        if user.verification_code != serializer.validated_data['code'] or user.verification_expiry < timezone.now():
            return Response({"error": "Invalid or expired code"}, status=status.HTTP_400_BAD_REQUEST)
        user.verification_code = None
        user.verification_expiry = None
        user.save()
        return Response({
            'user': UserSerializer(user).data,
            'tokens': get_tokens_for_user(user)
        })
