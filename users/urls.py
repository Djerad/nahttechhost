from django.urls import path
from .views import AllUsersView, LogoutView, ProfileView, RegisterView, LoginView, RequestOTPView, ResetPasswordView, VerifyOTPView

urlpatterns = [
    path("signup/", RegisterView.as_view()),
    path("login/", LoginView.as_view()),
    path("request-otp/", RequestOTPView.as_view()),
    path("verify-otp/", VerifyOTPView.as_view()),
    path("reset-password/", ResetPasswordView.as_view()),
    path("profile/", ProfileView.as_view(), name="profile"),
    path('users/', AllUsersView.as_view(), name='all-users'),
    path("logout/", LogoutView.as_view()),
]
