FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    EXAM_DATABASE=/data/database.db \
    EXAM_SECRET_FILE=/data/session.key \
    TZ=Asia/Shanghai

WORKDIR /app
COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt \
    && install -d -m 0700 -o 10001 -g 10001 /data

COPY app.py accounts.py db.py questions.csv ./
COPY static/ ./static/
COPY templates/ ./templates/

USER 10001:10001
EXPOSE 32220
HEALTHCHECK --interval=15s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-c", "from urllib.request import urlopen; urlopen('http://127.0.0.1:32220/login', timeout=3).close()"]
CMD ["python", "-m", "waitress", "--listen=0.0.0.0:32220", "app:app"]
