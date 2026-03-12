import requests

from rest_framework.response import Response
from rest_framework.views import APIView


BOOK_SERVICE_URL = "http://book-service:8000"


class HealthView(APIView):
    def get(self, request):
        return Response({"service": "recommendation-ai-service", "status": "ok"})


class RecommendView(APIView):
    """
    GET /recommendations/?customer_id=1
    Simple demo recommender: returns the latest books from book-service.
    """

    def get(self, request):
        customer_id = request.query_params.get("customer_id")

        try:
            resp = requests.get(f"{BOOK_SERVICE_URL}/books/", timeout=5)
            books = resp.json() if resp.status_code == 200 else []
        except requests.RequestException:
            books = []

        return Response(
            {
                "customer_id": customer_id,
                "recommendations": books[:5],
            }
        )
