FROM python:3.13-slim-bookworm

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

RUN groupadd --gid 10001 tasks \
    && useradd --uid 10001 --gid 10001 --no-create-home tasks \
    && install -d -o 10001 -g 10001 /data \
    && touch /data/.keep

COPY app.py ./
COPY templates/ ./templates/
COPY static/ ./static/

USER 10001:10001
EXPOSE 8000
CMD ["python", "-u", "app.py"]
