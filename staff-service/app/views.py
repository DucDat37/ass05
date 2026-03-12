from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Staff
from .serializers import StaffSerializer


class StaffListCreate(APIView):
    """
    GET  /staff/  : danh sách nhân viên
    POST /staff/  : tạo nhân viên mới
    """

    def get(self, request):
        staff_list = Staff.objects.all()
        serializer = StaffSerializer(staff_list, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = StaffSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class StaffDetail(APIView):
    """
    GET    /staff/<id>/ : chi tiết nhân viên
    PUT    /staff/<id>/ : cập nhật nhân viên
    DELETE /staff/<id>/ : xóa nhân viên
    """

    def get(self, request, pk: int):
        try:
            staff = Staff.objects.get(pk=pk)
        except Staff.DoesNotExist:
            return Response({"detail": "Staff not found"}, status=status.HTTP_404_NOT_FOUND)

        return Response(StaffSerializer(staff).data, status=status.HTTP_200_OK)

    def put(self, request, pk: int):
        try:
            staff = Staff.objects.get(pk=pk)
        except Staff.DoesNotExist:
            return Response({"detail": "Staff not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = StaffSerializer(staff, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk: int):
        try:
            staff = Staff.objects.get(pk=pk)
        except Staff.DoesNotExist:
            return Response({"detail": "Staff not found"}, status=status.HTTP_404_NOT_FOUND)

        staff.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
