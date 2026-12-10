"""Capture local test evidence against the CI services."""
import json
import os
from pathlib import Path
import shlex
import subprocess

import django
from django.contrib.auth import get_user_model
from playwright.sync_api import expect, sync_playwright

evidence = Path("evidence")
evidence.mkdir(exist_ok=True)
base = "http://127.0.0.1:8000"
api = f"{base}/djangoapp/"
cookie_jar = evidence.parent / "demo.cookies"
password = os.environ["DEMO_PASSWORD"]
root_password = os.environ["DEMO_ROOT_PASSWORD"]
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "djangoproj.settings")
django.setup()

get_user_model().objects.create_superuser("root", "", root_password)

def curl(*args):
    return subprocess.check_output(["curl", "-fsS", *args], text=True)

def csrf():
    jar_lines = cookie_jar.read_text().splitlines()
    return next(line.split("\t")[-1] for line in jar_lines if "\tcsrftoken\t" in line)

def record(name, endpoint, args=(), command=None):
    url = api + endpoint
    raw = curl(*args, url)
    (evidence / f"{name}.txt").write_text(f"$ {command or shlex.join(['curl', '-fsS', *args, url])}\n{raw.strip()}\n")
    return json.loads(raw)

cookies = ("-b", str(cookie_jar), "-c", str(cookie_jar))
curl("-c", str(cookie_jar), api + "session")
login = json.dumps({"userName": "haikal-demo", "password": password})
result = record("loginuser", "login", (*cookies, "-H", "Content-Type: application/json",
                "-H", "X-CSRFToken: " + csrf(), "--data", login),
                'curl -fsS -b "$COOKIE_JAR" -c "$COOKIE_JAR" -H "Content-Type: application/json" '
                '-H "X-CSRFToken: $CSRF_TOKEN" --data ' + shlex.quote(login) + " " + api + "login")
assert result["status"] == "Authenticated"
result = record("logoutuser", "logout", (*cookies, "-X", "GET", "-H", "X-CSRFToken: " + csrf()),
                'curl -fsS -b "$COOKIE_JAR" -c "$COOKIE_JAR" -X GET '
                '-H "X-CSRFToken: $CSRF_TOKEN" ' + api + "logout")
assert result == {"userName": "", "status": "Logged out"}
assert json.loads(curl("-b", str(cookie_jar), api + "session"))["userName"] == ""
assert record("getdealerreviews", "reviews/dealer/15")["reviews"]
assert len(record("getalldealers", "get_dealers")["dealers"]) == 50
assert record("getdealerbyid", "dealer/15")["dealer"][0]["id"] == 15
kansas = record("getdealersbyState", "get_dealers/Kansas")["dealers"]
assert kansas and all(dealer["state"] == "Kansas" for dealer in kansas)
catalog = record("getallcarmakes", "get_cars")
assert catalog["CarMakes"] and catalog["CarModels"]
assert record("analyzereview", "analyze/Fantastic%20services")["sentiment"] == "positive"
(evidence / "django_server.txt").write_text(Path("django.log").read_text())

def capture(page, name):
    page.bring_to_front()
    page.evaluate("new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
    subprocess.run(["import", "-window", "root", str(evidence / (name + ".png"))], check=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(
        channel="chrome", headless=False,
        args=["--no-sandbox", "--window-position=0,0", "--window-size=1280,900",
              "--disable-search-engine-choice-screen", "--no-first-run"],
    )
    admin = browser.new_page(no_viewport=True)
    admin.goto(base + "/admin/")
    admin.get_by_label("Username").fill("root")
    admin.get_by_label("Password").fill(root_password)
    admin.get_by_role("button", name="Log in").click()
    expect(admin.get_by_role("link", name="Car models")).to_be_visible()
    expect(admin.locator("#user-tools")).to_contain_text("root")
    capture(admin, "admin_login")
    admin.get_by_role("button", name="Log out").click()
    expect(admin.get_by_text("Thanks for spending some quality time with the web site today.")).to_be_visible()
    capture(admin, "admin_logout")
    admin.close()

    page = browser.new_page(no_viewport=True)
    page.goto(base)
    expect(page.get_by_role("link", name="Holdlamis Car Dealership")).to_be_visible()
    expect(page.get_by_role("columnheader", name="Review Dealer")).to_have_count(0)
    capture(page, "get_dealers")
    page.get_by_role("link", name="Login").click()
    page.get_by_label("Username").fill("haikal-demo")
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Login").click()
    expect(page.get_by_text("haikal-demo", exact=True)).to_be_visible()
    expect(page.get_by_role("columnheader", name="Review Dealer")).to_be_visible()
    capture(page, "get_dealers_loggedin")
    page.get_by_label("Filter by state").select_option("Kansas")
    expect(page).to_have_url(base + "/dealers/Kansas")
    expect(page.get_by_role("cell", name="Kansas", exact=True).first).to_be_visible()
    capture(page, "dealersbystate")
    page.goto(base + "/dealer/15")
    expect(page.get_by_role("heading", name="Customer reviews")).to_be_visible()
    expect(page.get_by_role("article").first).to_be_visible()
    capture(page, "dealer_id_reviews")
    page.get_by_role("link", name="Post Review").click()
    review = "Fantastic services. The team explained the pricing and made the test drive easy."
    page.get_by_label("Your review").fill(review)
    page.get_by_label("Purchase date").fill("2025-11-24")
    page.get_by_label("Car make and model").select_option(index=1)
    expect(page.get_by_label("Car year")).not_to_have_value("")
    capture(page, "dealership_review_submission")
    page.get_by_role("button", name="Post Review").click()
    posted_review = page.get_by_role("article").filter(has_text=review)
    expect(posted_review.get_by_role("heading", name="Haikal Ariff")).to_be_visible()
    expect(posted_review.get_by_role("img", name="positive sentiment")).to_be_visible()
    capture(page, "added_review")
    page.goto(base + "/register")
    for field in ("Username", "First Name", "Last Name", "Email", "Password"):
        expect(page.get_by_label(field)).to_be_visible()
    browser.close()
print("Captured Django and browser evidence.")
