from django.urls import path

from .views import OrderDetail, OrderItemListCreate, OrderListCreate

urlpatterns = [
    path("orders/", OrderListCreate.as_view()),
    path("orders/<int:pk>/", OrderDetail.as_view()),
    path("order-items/", OrderItemListCreate.as_view()),
]

