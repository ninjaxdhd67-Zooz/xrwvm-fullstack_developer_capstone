import os
from urllib.parse import quote

import requests
from dotenv import load_dotenv

load_dotenv()
BACKEND_URL = os.getenv("backend_url", "http://127.0.0.1:3030").rstrip("/")
SENTIMENT_URL = os.getenv("sentiment_analyzer_url", "http://127.0.0.1:5050").rstrip("/")


def get_request(endpoint):
    response = requests.get(f"{BACKEND_URL}/{endpoint}", timeout=5)
    response.raise_for_status()
    return response.json()


def analyze_review_sentiments(text):
    response = requests.get(f"{SENTIMENT_URL}/analyze/{quote(text, safe='')}", timeout=5)
    response.raise_for_status()
    return response.json()["sentiment"]


def post_review(data):
    response = requests.post(f"{BACKEND_URL}/insert_review", json=data, timeout=5)
    response.raise_for_status()
    return response.json()
