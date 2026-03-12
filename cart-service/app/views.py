import requests

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Cart
from .serializers import CartSerializer, CartItemSerializer


BOOK_SERVICE_URL = "http://book-service:8000"


class CartListCreate(APIView):
    """
    - GET /carts/  : trả về tất cả cart
    - POST /carts/ : tạo cart mới với customer_id
      body ví dụ: {"customer_id": 1}
    """

    def get(self, request):
        carts = Cart.objects.all()
        serializer = CartSerializer(carts, many=True)
        return Response(serializer.data)

    def post(self, request):
        # Chỉ cho phép tạo với customer_id, items để rỗng ban đầu
        serializer = CartSerializer(data=request.data)

        if serializer.is_valid():
            cart = Cart.objects.create(
                customer_id=serializer.validated_data['customer_id']
            )
            output_serializer = CartSerializer(cart)
            return Response(output_serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CartItemCreate(APIView):
    """
    POST /cart-items/
    body ví dụ:
    {
      "cart": 1,
      "book_id": 2,
      "quantity": 3
    }

    - Gọi book-service GET /books/<book_id>/ để kiểm tra book tồn tại
    - Nếu tồn tại -> tạo CartItem
    """

    def post(self, request):
        serializer = CartItemSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        book_id = serializer.validated_data["book_id"]

        # Kiểm tra book ở book-service
        try:
            resp = requests.get(f"{BOOK_SERVICE_URL}/books/{book_id}/", timeout=5)
        except requests.RequestException:
            return Response(
                {"detail": "Book service is unavailable"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        if resp.status_code == 404:
            return Response(
                {"detail": "Book not found"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if resp.status_code != 200:
            return Response(
                {"detail": "Error when calling book service"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        # Book tồn tại -> tạo CartItem
        cart_item = serializer.save()
        output_serializer = CartItemSerializer(cart_item)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)


class CartByCustomer(APIView):
    """
    GET /carts/<customer_id>/
    - Trả về cart (kèm items) theo customer_id
    """

    def get(self, request, customer_id):
        try:
            cart = Cart.objects.get(customer_id=customer_id)
        except Cart.DoesNotExist:
            return Response({"detail": "Cart not found"}, status=status.HTTP_404_NOT_FOUND)

        return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)


class CartClear(APIView):
    """
    DELETE /carts/<customer_id>/clear/
    - Xóa toàn bộ cart items của customer
    """

    def delete(self, request, customer_id):
        try:
            cart = Cart.objects.get(customer_id=customer_id)
        except Cart.DoesNotExist:
            return Response({"detail": "Cart not found"}, status=status.HTTP_404_NOT_FOUND)

        cart.items.all().delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CartItemDetail(APIView):
    """
    PUT /cart-items/<id>/     - Cập nhật số lượng
    DELETE /cart-items/<id>/  - Xóa sản phẩm
    """

    def put(self, request, pk: int):
        from .models import CartItem

        try:
            item = CartItem.objects.get(pk=pk)
        except CartItem.DoesNotExist:
            return Response({"detail": "Cart item not found"}, status=status.HTTP_404_NOT_FOUND)

        if "quantity" not in request.data:
            return Response({"quantity": "This field is required."}, status=status.HTTP_400_BAD_REQUEST)

        serializer = CartItemSerializer(item, data={"quantity": request.data.get("quantity")}, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk: int):
        from .models import CartItem

        try:
            item = CartItem.objects.get(pk=pk)
        except CartItem.DoesNotExist:
            return Response({"detail": "Cart item not found"}, status=status.HTTP_404_NOT_FOUND)

        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
