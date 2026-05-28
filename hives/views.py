from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Hive
from users.models import User
from .serializers import HiveSerializer


class CreateHiveView(APIView):
    def post(self, request):
        serializer = HiveSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserHivesView(APIView):
    # permission_classes = [IsAuthenticated]
    def get(self, request, user_id):
        if not User.objects.filter(id=user_id).exists():
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        hives = Hive.objects.filter(user_id=user_id)
        serializer = HiveSerializer(hives, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class HiveByMacView(APIView):
    def get(self, request, mac):
        hive = Hive.objects.filter(mac_address=mac).first()
        if not hive:
            return Response({"error": "This Pi is not registered"}, status=status.HTTP_404_NOT_FOUND)
        return Response({"hive_id": hive.id}, status=status.HTTP_200_OK)

class HiveDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, hive_id):
        hive = Hive.objects.filter(id=hive_id, user_id=request.user.id).first()
        if not hive:
            return Response({"error": "Hive not found or not yours"}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = HiveSerializer(hive)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, hive_id):
        hive = Hive.objects.filter(id=hive_id, user_id=request.user.id).first()
        if not hive:
            return Response({"error": "Hive not found or not yours"}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = HiveSerializer(hive, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

