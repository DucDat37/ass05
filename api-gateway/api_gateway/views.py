from __future__ import annotations

import json

from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.csrf import csrf_exempt
import requests
from requests import Response as RequestsResponse

from accounts.models import UserRole

BOOK_SERVICE_URL = "http://book-service:8000"
CARD_SERVICE_URL = "http://cart-service:8000"
STAFF_SERVICE_URL = "http://staff-service:8000"
CUSTOMER_SERVICE_URL = "http://customer-service:8000"
MANAGER_SERVICE_URL = "http://manager-service:8000"
CATALOG_SERVICE_URL = "http://catalog-service:8000"
ORDER_SERVICE_URL = "http://order-service:8000"
PAYMENT_SERVICE_URL = "http://payment-service:8000"
SHIPPING_SERVICE_URL = "http://shipping-service:8000"
COMMENT_RATING_SERVICE_URL = "http://comment-rating-service:8000"
RECOMMENDATION_AI_SERVICE_URL = "http://recommendation-ai-service:8000"


def dashboard(request):
    """Trang chủ dashboard - truy cập tất cả service."""
    return render(request, "dashboard.html")

def homepage(request):
    if not request.user.is_authenticated:
        return redirect("/login/")

    try:
        role = request.user.role_profile.role  # type: ignore[attr-defined]
    except Exception:
        role = None

    if role != UserRole.Role.CUSTOMER:
        return redirect("/login/")

    customer_id = None
    try:
        customer_id = request.user.role_profile.customer_id  # type: ignore[attr-defined]
    except Exception:
        customer_id = None

    try:
        r = requests.get(f"{BOOK_SERVICE_URL}/books/", timeout=5)
        books = r.json() if r.status_code == 200 else []
    except requests.RequestException:
        books = []

    books = books or []

    # cart count (sum quantities) for nav badge
    cart_count = 0
    if customer_id:
        try:
            resp = requests.get(f"{CARD_SERVICE_URL}/carts/{customer_id}/", timeout=5)
            if resp.status_code == 200:
                payload = resp.json() or {}
                items = payload.get("items") if isinstance(payload, dict) else None
                if isinstance(items, list):
                    cart_count = sum(int(i.get("quantity") or 0) for i in items if isinstance(i, dict))
        except requests.RequestException:
            cart_count = 0

    # keep homepage fast/readable
    books = books[:24]
    featured_books = books[:8]
    best_sellers = books[8:16] if len(books) > 8 else books[:8]
    recommended_books = books[16:24] if len(books) > 16 else books[:8]
    categories = [
        {"key": "Technology", "icon": "💻"},
        {"key": "Business", "icon": "💼"},
        {"key": "Self Development", "icon": "🌱"},
        {"key": "Science", "icon": "🔬"},
        {"key": "Novel", "icon": "📖"},
        {"key": "Children Books", "icon": "🧸"},
    ]

    return render(
        request,
        "homepage.html",
        {
            "user_role": role,
            "identifier": request.user.username,
            "customer_id": customer_id,
            "cart_count": cart_count,
            "featured_books": featured_books,
            "best_sellers": best_sellers,
            "recommended_books": recommended_books,
            "categories": categories,
        },
    )


def login_page(request):
    error = request.GET.get("error")
    return render(request, "login.html", {"error": error})


def register_page(request):
    return render(request, "register.html")


def _json_response(payload: dict, status: int = 200) -> HttpResponse:
    return HttpResponse(
        content=json.dumps(payload).encode("utf-8"),
        status=status,
        content_type="application/json",
    )


def _normalize_role(role: str | None) -> str:
    role = (role or "").strip().lower()
    if role in (UserRole.Role.CUSTOMER, UserRole.Role.STAFF, UserRole.Role.MANAGER):
        return role
    return UserRole.Role.CUSTOMER


@csrf_exempt
def auth_register(request):
    if request.method != "POST":
        return _json_response({"detail": "Method not allowed"}, status=405)

    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return _json_response({"detail": "Invalid JSON"}, status=400)

    identifier = (data.get("identifier") or "").strip()
    password = data.get("password") or ""
    role = _normalize_role(data.get("role"))

    if not identifier:
        return _json_response({"detail": "identifier is required"}, status=400)
    if not password or len(password) < 4:
        return _json_response({"detail": "password must be at least 4 characters"}, status=400)

    if User.objects.filter(username=identifier).exists():
        return _json_response({"detail": "Account already exists"}, status=409)

    user = User.objects.create_user(username=identifier, password=password)
    role_profile = UserRole.objects.create(user=user, role=role)

    # If customer, create customer record in customer-service and store mapping.
    if role == UserRole.Role.CUSTOMER:
        if "@" not in identifier:
            user.delete()
            return _json_response({"detail": "Customer account requires email identifier"}, status=400)
        try:
            payload = {"name": identifier.split("@", 1)[0] or "Customer", "email": identifier, "job": "OTHER"}
            resp = requests.post(f"{CUSTOMER_SERVICE_URL}/customers/", json=payload, timeout=8)
            if resp.status_code in (200, 201):
                role_profile.customer_id = resp.json().get("id")
                role_profile.save(update_fields=["customer_id"])
            else:
                # rollback user if upstream reject
                user.delete()
                return _json_response({"detail": "Failed to create customer profile"}, status=502)
        except requests.RequestException:
            user.delete()
            return _json_response({"detail": "Customer service is unavailable"}, status=503)

    return _json_response(
        {"ok": True, "user": {"id": user.id, "identifier": user.username, "role": role, "customer_id": role_profile.customer_id}},
        status=201,
    )


@csrf_exempt
def auth_login(request):
    if request.method != "POST":
        if "text/html" in (request.META.get("HTTP_ACCEPT") or ""):
            return redirect("/login/?error=Method%20not%20allowed")
        return _json_response({"detail": "Method not allowed"}, status=405)

    is_json = (request.META.get("CONTENT_TYPE") or "").lower().startswith("application/json")
    wants_html = not is_json

    if is_json:
        try:
            data = json.loads(request.body.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            return _json_response({"detail": "Invalid JSON"}, status=400)
        identifier = (data.get("identifier") or "").strip()
        password = data.get("password") or ""
        role = _normalize_role(data.get("role"))
    else:
        identifier = (request.POST.get("identifier") or "").strip()
        password = request.POST.get("password") or ""
        role = _normalize_role(request.POST.get("role"))

    user = authenticate(request, username=identifier, password=password)
    if not user:
        if wants_html:
            return redirect("/login/?error=Invalid%20credentials")
        return _json_response({"detail": "Invalid credentials"}, status=401)

    # optional role check (only block if a role is set and mismatched)
    try:
        stored_role = user.role_profile.role  # type: ignore[attr-defined]
    except Exception:
        stored_role = None

    if stored_role and stored_role != role:
        if wants_html:
            return redirect(f"/login/?error=Role%20mismatch.%20Expected%20{stored_role}.")
        return _json_response({"detail": f"Role mismatch. Expected {stored_role}."}, status=403)

    login(request, user)
    resolved_role = stored_role or role

    # Resolve customer_id if missing (best-effort).
    if resolved_role == UserRole.Role.CUSTOMER:
        try:
            profile = user.role_profile  # type: ignore[attr-defined]
            if not profile.customer_id and "@" in user.username:
                try:
                    resp = requests.get(f"{CUSTOMER_SERVICE_URL}/customers/", timeout=8)
                    if resp.status_code == 200:
                        for c in resp.json() or []:
                            if (c.get("email") or "").lower() == user.username.lower():
                                profile.customer_id = c.get("id")
                                profile.save(update_fields=["customer_id"])
                                break
                except requests.RequestException:
                    pass
        except Exception:
            pass

    if wants_html:
        if resolved_role == UserRole.Role.CUSTOMER:
            return redirect("/homepage/")
        return redirect("/")

    try:
        customer_id = user.role_profile.customer_id  # type: ignore[attr-defined]
    except Exception:
        customer_id = None
    return _json_response({"ok": True, "user": {"id": user.id, "identifier": user.username, "role": resolved_role, "customer_id": customer_id}})


def book_list(request):
    try:
        r = requests.get(f"{BOOK_SERVICE_URL}/books/")
        books = r.json() if r.status_code == 200 else []
    except requests.RequestException:
        books = []

    return render(request, "books.html", {"books": books})


def view_cart(request, customer_id: int):
    # UI page: data is loaded via fetch() from /api/cart/...
    return render(request, "cart.html", {"customer_id": customer_id, "identifier": getattr(request.user, "username", "")})


def checkout_page(request, customer_id: int):
    return render(
        request,
        "checkout.html",
        {"customer_id": customer_id, "identifier": getattr(request.user, "username", "")},
    )


def order_success_page(request, order_id: int):
    return render(
        request,
        "order_success.html",
        {"order_id": order_id, "identifier": getattr(request.user, "username", "")},
    )


def payment_page(request, customer_id: int, order_id: int):
    return render(
        request,
        "payment.html",
        {"customer_id": customer_id, "order_id": order_id, "identifier": getattr(request.user, "username", "")},
    )


def shipment_page(request, customer_id: int, order_id: int):
    return render(
        request,
        "shipment.html",
        {"customer_id": customer_id, "order_id": order_id, "identifier": getattr(request.user, "username", "")},
    )

def book_detail_page(request, book_id: int):
    customer_id = None
    try:
        if request.user.is_authenticated:
            customer_id = request.user.role_profile.customer_id  # type: ignore[attr-defined]
    except Exception:
        customer_id = None

    return render(
        request,
        "book_detail.html",
        {
            "book_id": book_id,
            "customer_id": customer_id,
            "identifier": getattr(request.user, "username", ""),
        },
    )


def orders_page(request, customer_id: int):
    return render(
        request,
        "orders.html",
        {"customer_id": customer_id, "identifier": getattr(request.user, "username", "")},
    )


def order_detail_page(request, customer_id: int, order_id: int):
    return render(
        request,
        "order_detail.html",
        {"customer_id": customer_id, "order_id": order_id, "identifier": getattr(request.user, "username", "")},
    )


def staff_list(request):
    try:
        r = requests.get(f"{STAFF_SERVICE_URL}/staff/")
        staff = r.json() if r.status_code == 200 else []
    except requests.RequestException:
        staff = []

    return render(request, "staff.html", {"staff": staff})


SERVICE_BASE_URLS: dict[str, str] = {
    "customer": CUSTOMER_SERVICE_URL,
    "book": BOOK_SERVICE_URL,
    "cart": CARD_SERVICE_URL,
    "staff": STAFF_SERVICE_URL,
    "manager": MANAGER_SERVICE_URL,
    "catalog": CATALOG_SERVICE_URL,
    "order": ORDER_SERVICE_URL,
    "payment": PAYMENT_SERVICE_URL,
    "shipping": SHIPPING_SERVICE_URL,
    "comment-rating": COMMENT_RATING_SERVICE_URL,
    "recommendation-ai": RECOMMENDATION_AI_SERVICE_URL,
}


def _proxy_request(request, *, base_url: str, path: str) -> HttpResponse:
    # Preserve trailing slash in `path` because upstream Django services rely on it
    # (APPEND_SLASH=True will raise on POST without slash).
    if path:
        url = f"{base_url.rstrip('/')}/{path.lstrip('/')}"
    else:
        url = base_url.rstrip("/")
    if request.META.get("QUERY_STRING"):
        url = f"{url}?{request.META['QUERY_STRING']}"

    headers = {}
    content_type = request.META.get("CONTENT_TYPE")
    if content_type:
        headers["Content-Type"] = content_type

    try:
        resp: RequestsResponse = requests.request(
            method=request.method,
            url=url,
            data=request.body if request.body else None,
            headers=headers,
            timeout=10,
        )
    except requests.RequestException:
        return HttpResponse(
            content=b'{"detail":"Upstream service is unavailable"}',
            status=503,
            content_type="application/json",
        )

    response = HttpResponse(
        content=resp.content,
        status=resp.status_code,
        content_type=resp.headers.get("Content-Type", "application/json"),
    )
    return response


@csrf_exempt
def service_proxy(request, service: str, path: str = ""):
    base_url = SERVICE_BASE_URLS.get(service)
    if not base_url:
        return HttpResponse(
            content=b'{"detail":"Unknown service"}',
            status=404,
            content_type="application/json",
        )

    return _proxy_request(request, base_url=base_url, path=path or "")
