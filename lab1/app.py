import argparse
import os
import signal
from time import sleep

from flask import Flask, abort, redirect, render_template, request, url_for
from sqlalchemy import Boolean, Column, Integer, MetaData, String, Table, create_engine, select
from sqlalchemy.engine import URL
from sqlalchemy.exc import OperationalError, SQLAlchemyError
from waitress import serve


def database_url():
    if "POSTGRES_HOST" in os.environ:
        return URL.create(
            "postgresql+psycopg",
            username=os.environ["POSTGRES_USER"],
            password=os.environ["POSTGRES_PASSWORD"],
            host=os.environ["POSTGRES_HOST"],
            database=os.environ["POSTGRES_DB"],
        )
    return URL.create("sqlite", database=os.getenv("TASKS_DB_PATH", "/data/tasks.sqlite3"))


url = database_url()
connection_options = {"connect_timeout": 3} if url.get_backend_name() == "postgresql" else {}
engine = create_engine(url, connect_args=connection_options, pool_pre_ping=True)
metadata = MetaData()
tasks = Table(
    "tasks",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("title", String(120), nullable=False),
    Column("done", Boolean, nullable=False, default=False),
)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024


@app.get("/")
def index():
    with engine.connect() as connection:
        entries = connection.execute(select(tasks).order_by(tasks.c.id.desc())).mappings().all()
    return render_template("index.html", tasks=entries)


@app.post("/tasks")
def add_task():
    title = request.form.get("title", "").strip()
    if not 1 <= len(title) <= 120:
        abort(400, description="Введите задачу длиной от 1 до 120 символов.")
    with engine.begin() as connection:
        connection.execute(tasks.insert().values(title=title))
    return redirect(url_for("index"), code=303)


@app.post("/tasks/<int:task_id>/toggle")
def toggle_task(task_id):
    with engine.begin() as connection:
        connection.execute(tasks.update().where(tasks.c.id == task_id).values(done=~tasks.c.done))
    return redirect(url_for("index"), code=303)


@app.post("/tasks/<int:task_id>/delete")
def delete_task(task_id):
    with engine.begin() as connection:
        connection.execute(tasks.delete().where(tasks.c.id == task_id))
    return redirect(url_for("index"), code=303)


@app.get("/live")
def live():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    try:
        with engine.connect() as connection:
            connection.execute(select(tasks.c.id).limit(1)).first()
    except SQLAlchemyError:
        return {"status": "database unavailable"}, 503
    return {"status": "ok"}


def initialize(attempts):
    for attempt in range(1, attempts + 1):
        try:
            metadata.create_all(engine)
        except OperationalError:
            if attempt == attempts:
                raise
            print(f"Waiting for the database ({attempt}/{attempts})", flush=True)
            sleep(2)
        else:
            print("Database schema is ready", flush=True)
            return


def stop_server(_signal, _frame):
    raise SystemExit(0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", nargs="?", choices=("standalone", "init", "serve"), default="standalone")
    mode = parser.parse_args().mode
    if mode in ("standalone", "init"):
        initialize(attempts=30 if mode == "init" else 1)
    if mode in ("standalone", "serve"):
        signal.signal(signal.SIGTERM, stop_server)
        print("Listening on 0.0.0.0:8000", flush=True)
        serve(app, host="0.0.0.0", port=8000)
