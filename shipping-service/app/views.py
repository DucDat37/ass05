from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Shipment
from .serializers import ShipmentSerializer


class ShipmentListCreate(APIView):
    def get(self, request):
        shipments = Shipment.objects.all().order_by("-id")
        return Response(ShipmentSerializer(shipments, many=True).data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = ShipmentSerializer(data=request.data)
        if serializer.is_valid():
            shipment = serializer.save()
            return Response(ShipmentSerializer(shipment).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ShipmentDetail(APIView):
    def get(self, request, pk: int):
        try:
            shipment = Shipment.objects.get(pk=pk)
        except Shipment.DoesNotExist:
            return Response({"detail": "Shipment not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(ShipmentSerializer(shipment).data, status=status.HTTP_200_OK)

    def put(self, request, pk: int):
        """
        PUT /shipments/<id>/ — cập nhật trạng thái (và các field khác nếu gửi lên).
        """
        try:
            shipment = Shipment.objects.get(pk=pk)
        except Shipment.DoesNotExist:
            return Response({"detail": "Shipment not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = ShipmentSerializer(shipment, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk: int):
        try:
            shipment = Shipment.objects.get(pk=pk)
        except Shipment.DoesNotExist:
            return Response({"detail": "Shipment not found"}, status=status.HTTP_404_NOT_FOUND)

        shipment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
