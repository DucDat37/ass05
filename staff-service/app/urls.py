from django.urls import path
from .views import StaffDetail, StaffListCreate

urlpatterns = [
    path('staff/', StaffListCreate.as_view()),
    path("staff/<int:pk>/", StaffDetail.as_view()),
]
