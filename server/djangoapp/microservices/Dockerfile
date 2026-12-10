FROM python:3.12-slim-bookworm
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt gunicorn
COPY app.py ./
COPY sentiment ./sentiment
ENV PORT=5050
EXPOSE 5050
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:$PORT app:app"]
