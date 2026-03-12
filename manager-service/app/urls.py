from django.urls import path

from .views import HealthView, ManagerDetail, ManagerListCreate

urlpatterns = [
    path("health/", HealthView.as_view()),
    path("managers/", ManagerListCreate.as_view()),
    path("managers/<int:pk>/", ManagerDetail.as_view()),
]

