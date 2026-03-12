from django.contrib import admin
from django.urls import path, re_path

from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.dashboard, name='dashboard'),
    path("homepage/", views.homepage, name="homepage"),
    path("checkout/<int:customer_id>/", views.checkout_page, name="checkout_page"),
    path("payment/<int:customer_id>/<int:order_id>/", views.payment_page, name="payment_page"),
    path("shipment/<int:customer_id>/<int:order_id>/", views.shipment_page, name="shipment_page"),
    path("book/<int:book_id>/", views.book_detail_page, name="book_detail_page"),
    path("order-success/<int:order_id>/", views.order_success_page, name="order_success_page"),
    path("orders/<int:customer_id>/", views.orders_page, name="orders_page"),
    path("orders/<int:customer_id>/<int:order_id>/", views.order_detail_page, name="order_detail_page"),
    path("login/", views.login_page, name="login"),
    path("register/", views.register_page, name="register"),
    path("auth/register/", views.auth_register, name="auth_register"),
    path("auth/login/", views.auth_login, name="auth_login"),
    path('books/', views.book_list, name='book_list'),
    path('cart/<int:customer_id>/', views.view_cart, name='view_cart'),
    path('staff/', views.staff_list, name='staff_list'),

    # Proxy prefixes to microservices (test via a single gateway)
    # Examples:
    # - /api/book/books/           -> book-service /books/
    # - /api/customer/customers/   -> customer-service /customers/
    # - /api/order/orders/         -> order-service /orders/
    re_path(r"^api/(?P<service>[-a-z0-9]+)/(?P<path>.*)$", views.service_proxy),
    re_path(r"^api/(?P<service>[-a-z0-9]+)/?$", views.service_proxy),
]

