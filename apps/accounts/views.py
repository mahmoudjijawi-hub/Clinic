"""واجهات المصادقة وبيانات المستخدم الحالي."""
from django.contrib.auth import login, logout
from rest_framework import permissions, status
from rest_framework.views import APIView
from apps.common.responses import api_success
from .serializers import LoginSerializer, UserSerializer


class LoginAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        login(request, user)
        return api_success(data=UserSerializer(user).data, message="تم تسجيل الدخول بنجاح")


class LogoutAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        logout(request)
        return api_success(message="تم تسجيل الخروج بنجاح", http_status=status.HTTP_200_OK)


class MeAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return api_success(data=UserSerializer(request.user).data)
