import requests

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Address, Customer
from .serializers import AddressSerializer, CustomerSerializer


CART_SERVICE_URL = "http://cart-service:8000"


def _get_or_create_cart_id(customer_id: int) -> int | None:
    """
    Use cart-service GET /carts/<customer_id>/ to resolve cart id;
    if missing, we create it via POST /carts/.
    """
    try:
        resp = requests.get(f"{CART_SERVICE_URL}/carts/{customer_id}/", timeout=5)
        if resp.status_code == 200:
            return resp.json().get("id")
    except requests.RequestException:
        return None

    try:
        created = requests.post(f"{CART_SERVICE_URL}/carts/", json={"customer_id": customer_id}, timeout=5)
        if created.status_code in (200, 201):
            return created.json().get("id")
    except requests.RequestException:
        return None

    return None


class CustomerListCreate(APIView):
    def get(self, request):
        customers = Customer.objects.all()
        serializer = CustomerSerializer(customers, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CustomerSerializer(data=request.data)

        if serializer.is_valid():
            customer = serializer.save()

            # gọi cart service để tạo cart (best-effort)
            try:
                requests.post(f"{CART_SERVICE_URL}/carts/", json={"customer_id": customer.id}, timeout=5)
            except requests.RequestException:
                pass

            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CustomerDetail(APIView):
    def get(self, request, pk: int):
        try:
            customer = Customer.objects.get(pk=pk)
        except Customer.DoesNotExist:
            return Response({"detail": "Customer not found"}, status=status.HTTP_404_NOT_FOUND)

        return Response(CustomerSerializer(customer).data)

    def put(self, request, pk: int):
        try:
            customer = Customer.objects.get(pk=pk)
        except Customer.DoesNotExist:
            return Response({"detail": "Customer not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = CustomerSerializer(customer, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk: int):
        try:
            customer = Customer.objects.get(pk=pk)
        except Customer.DoesNotExist:
            return Response({"detail": "Customer not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = CustomerSerializer(customer, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk: int):
        try:
            customer = Customer.objects.get(pk=pk)
        except Customer.DoesNotExist:
            return Response({"detail": "Customer not found"}, status=status.HTTP_404_NOT_FOUND)

        customer.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CustomerAddressListCreate(APIView):
    def get(self, request, pk: int):
        try:
            customer = Customer.objects.get(pk=pk)
        except Customer.DoesNotExist:
            return Response({"detail": "Customer not found"}, status=status.HTTP_404_NOT_FOUND)

        addresses = customer.addresses.all()
        return Response(AddressSerializer(addresses, many=True).data)

    def post(self, request, pk: int):
        try:
            customer = Customer.objects.get(pk=pk)
        except Customer.DoesNotExist:
            return Response({"detail": "Customer not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = AddressSerializer(data={**request.data, "customer": customer.id})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AddressDetail(APIView):
    def get(self, request, pk: int):
        try:
            address = Address.objects.get(pk=pk)
        except Address.DoesNotExist:
            return Response({"detail": "Address not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(AddressSerializer(address).data)

    def put(self, request, pk: int):
        try:
            address = Address.objects.get(pk=pk)
        except Address.DoesNotExist:
            return Response({"detail": "Address not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = AddressSerializer(address, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk: int):
        try:
            address = Address.objects.get(pk=pk)
        except Address.DoesNotExist:
            return Response({"detail": "Address not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = AddressSerializer(address, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk: int):
        try:
            address = Address.objects.get(pk=pk)
        except Address.DoesNotExist:
            return Response({"detail": "Address not found"}, status=status.HTTP_404_NOT_FOUND)

        address.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CustomerCartAction(APIView):
    """
    POST /customers/<id>/cart/
    body ví dụ: {"action": "add_item", "book_id": 2, "quantity": 3}
    """

    def post(self, request, pk: int):
        try:
            Customer.objects.get(pk=pk)
        except Customer.DoesNotExist:
            return Response({"detail": "Customer not found"}, status=status.HTTP_404_NOT_FOUND)

        action = request.data.get("action", "add_item")
        if action != "add_item":
            return Response({"detail": "Unsupported action"}, status=status.HTTP_400_BAD_REQUEST)

        cart_id = _get_or_create_cart_id(pk)
        if not cart_id:
            return Response({"detail": "Cart service is unavailable"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        payload = {
            "cart": cart_id,
            "book_id": request.data.get("book_id"),
            "quantity": request.data.get("quantity", 1),
        }

        try:
            resp = requests.post(f"{CART_SERVICE_URL}/cart-items/", json=payload, timeout=5)
        except requests.RequestException:
            return Response({"detail": "Cart service is unavailable"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        if resp.status_code not in (200, 201):
            return Response(resp.json() if resp.content else {"detail": "Cart operation failed"}, status=resp.status_code)

        return Response(resp.json(), status=status.HTTP_201_CREATED)


class JobList(APIView):
    def get(self, request):
        jobs = [{"key": key, "label": label} for key, label in Customer.Job.choices]
        return Response(jobs)