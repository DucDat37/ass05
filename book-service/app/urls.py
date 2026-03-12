from django.urls import path

from .views import (
    BookDetail,
    BookListCreate,
    BookPriceUpdate,
    CategoryList,
    PublisherDetail,
    PublisherListCreate,
)

urlpatterns = [
    path('books/', BookListCreate.as_view()),
    path('books/<int:pk>/', BookDetail.as_view()),
    path("books/<int:pk>/price/", BookPriceUpdate.as_view()),
    path("publishers/", PublisherListCreate.as_view()),
    path("publishers/<int:pk>/", PublisherDetail.as_view()),
    path("categories/", CategoryList.as_view()),
]
