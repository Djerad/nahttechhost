import random
from django.core.mail import send_mail
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.tokens import AccessToken
from .models import PasswordResetOTP, User
from .serializers import (
    RegisterSerializer,
    UserProfileSerializer,
    RequestOTPSerializer,
    VerifyOTPSerializer,
    ResetPasswordSerializer
)
from django.contrib.auth.hashers import check_password, make_password
from rest_framework.permissions import IsAuthenticated

class RegisterView(APIView):

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "User created"})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



from rest_framework_simplejwt.tokens import RefreshToken

class LoginView(APIView):

    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")

        user = User.objects.filter(email=email).first()

        if user and check_password(password, user.password):
            # Manually create token with custom user id
            refresh = RefreshToken()
            refresh["user_id"] = user.id
            refresh["email"] = user.email

            return Response({
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": user.fullname
            })

        return Response({"error": "Invalid credentials"}, status=400)

class RequestOTPView(APIView):

    def post(self, request):
        serializer = RequestOTPSerializer(data=request.data)

        if serializer.is_valid():
            email = serializer.validated_data["email"]

            otp = str(random.randint(100000, 999999))

            PasswordResetOTP.objects.create(
                email=email,
                otp=otp
            )

            send_mail(
                "Password Reset OTP",
                f"Your OTP is {otp}",
                "noreply@beehive.com",
                [email],
                fail_silently=False,
            )

            return Response({"message": "OTP sent to email"})

        return Response(serializer.errors)


class VerifyOTPView(APIView):

    def post(self, request):
        serializer = VerifyOTPSerializer(data=request.data)

        if serializer.is_valid():
            email = serializer.validated_data["email"]
            otp = serializer.validated_data["otp"]

            record = PasswordResetOTP.objects.filter(
                email=email,
                otp=otp
            ).last()

            if record and record.is_valid():
                return Response({"message": "OTP verified"})

            return Response({"error": "Invalid or expired OTP"}, status=400)

        return Response(serializer.errors)


class ResetPasswordView(APIView):

    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)

        if serializer.is_valid():
            email = serializer.validated_data["email"]
            new_password = serializer.validated_data["new_password"]
            confirm_password = serializer.validated_data["confirm_password"]

            if new_password != confirm_password:
                return Response({"error": "Passwords do not match"}, status=400)

            user = User.objects.filter(email=email).first()

            if not user:
                return Response({"error": "User not found"}, status=404)

            user.password = make_password(new_password)
            user.save()

            return Response({"message": "Password reset successful"})

        return Response(serializer.errors)
    

class AllUsersView(APIView):
    # permission_classes = [IsAuthenticated]

    def get(self, request):
        users = User.objects.all().values('id', 'email', 'fullname', 'wilaya')
        return Response(list(users), status=status.HTTP_200_OK)


class ProfileView(APIView):
    authentication_classes = []

    def get_user_from_token(self, request):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return None, Response({"error": "Authorization token is required"}, status=status.HTTP_401_UNAUTHORIZED)

        token = auth_header.split(" ", 1)[1]
        try:
            access_token = AccessToken(token)
            user_id = access_token.get("user_id")
        except Exception:
            return None, Response({"error": "Invalid or expired token"}, status=status.HTTP_401_UNAUTHORIZED)

        user = User.objects.filter(id=user_id).first()
        if not user:
            return None, Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        return user, None

    def get(self, request):
        user, error_response = self.get_user_from_token(request)
        if error_response:
            return error_response

        serializer = UserProfileSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request):
        user, error_response = self.get_user_from_token(request)
        if error_response:
            return error_response

        serializer = UserProfileSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    def post(self, request):
        # With a custom non-Django User, we can't blacklist via simplejwt
        # Logout is handled client-side by discarding the token
        return Response({"message": "Logged out successfully"}, status=status.HTTP_200_OK)
