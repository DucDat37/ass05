from django.urls import path

from .views import HealthView, RecommendView

urlpatterns = [
    path("health/", HealthView.as_view()),
    path("recommendations/", RecommendView.as_view()),
]

