from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Manager
from .serializers import ManagerSerializer


class HealthView(APIView):
    def get(self, request):
        return Response({"service": "manager-service", "status": "ok"})


class ManagerListCreate(APIView):
    def get(self, request):
        managers = Manager.objects.all().order_by("-id")
        return Response(ManagerSerializer(managers, many=True).data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = ManagerSerializer(data=request.data)
        if serializer.is_valid():
            manager = serializer.save()
            return Response(ManagerSerializer(manager).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ManagerDetail(APIView):
    def get(self, request, pk: int):
        try:
            manager = Manager.objects.get(pk=pk)
        except Manager.DoesNotExist:
            return Response({"detail": "Manager not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(ManagerSerializer(manager).data, status=status.HTTP_200_OK)

    def put(self, request, pk: int):
        try:
            manager = Manager.objects.get(pk=pk)
        except Manager.DoesNotExist:
            return Response({"detail": "Manager not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = ManagerSerializer(manager, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk: int):
        try:
            manager = Manager.objects.get(pk=pk)
        except Manager.DoesNotExist:
            return Response({"detail": "Manager not found"}, status=status.HTTP_404_NOT_FOUND)

        manager.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
