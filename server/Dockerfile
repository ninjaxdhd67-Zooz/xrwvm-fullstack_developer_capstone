FROM node:22-bookworm-slim AS frontend
WORKDIR /build
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/public ./public
COPY frontend/src ./src
RUN npm run build

FROM python:3.12-slim-bookworm
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY manage.py ./
COPY djangoproj ./djangoproj
COPY djangoapp ./djangoapp
COPY database/data/car_records.json ./database/data/car_records.json
COPY frontend/static ./frontend/static
COPY --from=frontend /build/build ./frontend/build
RUN python manage.py collectstatic --noinput
ENV PORT=8000
EXPOSE 8000
CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py seed_cars && exec gunicorn --bind 0.0.0.0:$PORT djangoproj.wsgi:application"]
