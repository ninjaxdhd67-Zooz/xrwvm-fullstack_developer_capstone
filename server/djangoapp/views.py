import json
import logging
from datetime import date
from functools import wraps
from urllib.parse import quote

from django.conf import settings
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import IntegrityError
from django.http import JsonResponse
from django.utils.crypto import constant_time_compare
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_http_methods, require_POST
from requests import RequestException

from .models import CarMake, CarModel
from .restapis import analyze_review_sentiments, get_request, post_review


logger = logging.getLogger(__name__)


def payload(view):
    @wraps(view)
    @require_POST
    def wrapped(request, *args, **kwargs):
        try:
            data = json.loads(request.body)
        except (ValueError, UnicodeError):
            data = None
        if not isinstance(data, dict):
            return response(400, message="A JSON object is required.")
        return view(request, data, *args, **kwargs)
    return wrapped


def response(status=200, **data):
    return JsonResponse({"status": status, **data}, status=status)


def service(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        try:
            return view(*args, **kwargs)
        except (RequestException, ValueError):
            logger.exception("Dealership service request failed")
            return response(502, message="A dealership service is temporarily unavailable.")
    return wrapped


@require_GET
@ensure_csrf_cookie
def session_user(request):
    return response(userName=request.user.get_username())


@payload
def login_user(request, data):
    user = authenticate(request, username=data.get("userName"), password=data.get("password"))
    if user is None:
        return response(401, message="Invalid username or password.")
    login(request, user)
    return JsonResponse({"userName": user.get_username(), "status": "Authenticated"})


@never_cache
@require_http_methods(["GET", "POST"])
def logout_request(request):
    # Django checks CSRF on POST. Require a matching token for the lab's GET client too.
    if request.method == "GET" and request.user.is_authenticated:
        token = request.headers.get("X-CSRFToken")
        cookie = request.COOKIES.get(settings.CSRF_COOKIE_NAME, "")
        if not token or not constant_time_compare(token, cookie):
            return response(403, message="A valid CSRF token is required.")
    logout(request)
    return JsonResponse({"userName": "", "status": "Logged out"})


@payload
def registration(request, data):
    fields = ["userName", "firstName", "lastName", "email", "password"]
    if any(not isinstance(data.get(key), str) or not data[key].strip() for key in fields):
        return response(400, message="Complete all five fields.")
    username, first_name, last_name, email = (data[key].strip() for key in fields[:-1])
    user = get_user_model()(username=username, first_name=first_name, last_name=last_name, email=email)
    try:
        validate_email(email)
        validate_password(data["password"], user)
        user.set_password(data["password"])
        user.full_clean()
        user.save()
    except ValidationError as error:
        return response(400, message=" ".join(error.messages))
    except IntegrityError:
        return response(409, message="Username already exists.")
    login(request, user)
    return JsonResponse({"userName": user.get_username(), "status": "Authenticated"}, status=201)


@require_GET
@service
def get_dealerships(request, state=None):
    endpoint = "fetchDealers" if state in (None, "All") else f"fetchDealers/{quote(state, safe='')}"
    return response(dealers=get_request(endpoint))


@require_GET
@service
def get_dealer_details(request, dealer_id):
    dealers = get_request(f"fetchDealer/{dealer_id}")
    return response(dealer=dealers) if dealers else response(404, message="Dealer not found.")


@require_GET
@service
def get_dealer_reviews(request, dealer_id):
    reviews = get_request(f"fetchReviews/dealer/{dealer_id}")
    for review in reviews:
        if not review.get("sentiment"):
            review["sentiment"] = analyze_review_sentiments(review["review"])
    return response(reviews=reviews)


@require_GET
def get_cars(request):
    models = CarModel.objects.select_related("make").order_by("make__name", "name", "year")
    return response(
        CarMakes=list(CarMake.objects.order_by("name").values("name", "description")),
        CarModels=[{"id": car.pk, "CarMake": car.make.name, "CarModel": car.name,
                    "CarType": car.body_type, "CarYear": car.year} for car in models],
    )


@require_GET
@service
def analyze_review(request, text):
    return response(sentiment=analyze_review_sentiments(text))


@payload
@service
def add_review(request, data):
    if not request.user.is_authenticated:
        return response(401, message="Sign in to post a review.")
    try:
        dealer_id = int(data["dealership"])
        model_id = int(data["model_id"])
        purchase_date = date.fromisoformat(data["purchase_date"])
        content = data["review"]
        if not isinstance(content, str) or not 1 <= len(content.strip()) <= 2000 or purchase_date > date.today():
            raise ValueError
    except (KeyError, ValueError, TypeError):
        return response(400, message="Enter a review, a model and a valid purchase date.")
    car = CarModel.objects.select_related("make").filter(pk=model_id).first()
    if not car or not get_request(f"fetchDealer/{dealer_id}"):
        return response(400, message="Select an existing model and dealership.")
    result = post_review({
        "name": request.user.get_full_name() or request.user.get_username(),
        "dealership": dealer_id, "review": content.strip(), "purchase": True,
        "purchase_date": purchase_date.isoformat(), "car_make": car.make.name,
        "car_model": car.name, "car_year": car.year, "sentiment": analyze_review_sentiments(content),
    })
    return response(201, review=result)
