from django.urls import path

from .views import CartByCustomer, CartClear, CartItemCreate, CartItemDetail, CartListCreate

urlpatterns = [
    path('carts/', CartListCreate.as_view()),
    path("carts/<int:customer_id>/", CartByCustomer.as_view()),
    path("carts/<int:customer_id>/clear/", CartClear.as_view()),
    path('cart-items/', CartItemCreate.as_view()),
    path("cart-items/<int:pk>/", CartItemDetail.as_view()),
]
