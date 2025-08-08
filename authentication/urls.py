# accounts/urls.py
from django.urls import path
from .views import SignupView, LoginView, MagicLinkRequestView, MagicLinkVerifyView, VerificationCodeView

urlpatterns = [
    path('signup/', SignupView.as_view()),
    path('login/', LoginView.as_view()),
    path('magic-link/request/', MagicLinkRequestView.as_view()),
    path('magic-link/verify/', MagicLinkVerifyView.as_view()),
    path('verify-code/', VerificationCodeView.as_view()),
]
