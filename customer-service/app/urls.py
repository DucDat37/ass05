from django.urls import path

from .views import (
    AddressDetail,
    CustomerAddressListCreate,
    CustomerCartAction,
    CustomerDetail,
    CustomerListCreate,
    JobList,
)

urlpatterns = [
    path('customers/', CustomerListCreate.as_view()),
    path("customers/<int:pk>/", CustomerDetail.as_view()),
    path("customers/<int:pk>/addresses/", CustomerAddressListCreate.as_view()),
    path("addresses/<int:pk>/", AddressDetail.as_view()),
    path("customers/<int:pk>/cart/", CustomerCartAction.as_view()),
    path("jobs/", JobList.as_view()),
]