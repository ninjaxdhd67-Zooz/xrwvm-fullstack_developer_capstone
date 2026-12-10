# Cars Dealership — fullstack_developer_capstone

Cars Dealership is a full-stack capstone for browsing U.S. dealership branches,
filtering by state, creating a customer account, and reading or posting reviews.

React renders the customer interface. Django handles accounts, the admin site,
the vehicle catalog in SQLite, and the public API. Express stores dealers and
reviews in MongoDB. Flask uses VADER to classify review sentiment.

## Local setup

With Docker and Compose installed, run `docker compose up --build`, then open
[http://127.0.0.1:8000/](http://127.0.0.1:8000/). Register from the home page.
Create an admin user separately with
`docker compose exec web python manage.py createsuperuser`.

The [CI workflow](.github/workflows/ci.yml) builds the frontend, migrates the
database, starts all three application services and runs API smoke checks
against a dedicated MongoDB service.

For independent service containers, set `backend_url` and
`sentiment_analyzer_url` on Django, and set `MONGODB_URI` on Express.
Use a private MongoDB service, a durable database path if keeping SQLite,
and a strong `DJANGO_SECRET_KEY`. Set `DJANGO_DEBUG=0` and configure
`DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS` for the HTTPS hostname.
