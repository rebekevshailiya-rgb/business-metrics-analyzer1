"""Проверка Celery с отдельной тестовой БД и очередью в памяти."""
import os
import tempfile
import time
from pathlib import Path


def main():
    with tempfile.TemporaryDirectory() as tmp:
        os.environ.update(
            CELERY_BROKER_URL="memory://",
            CELERY_RESULT_BACKEND="cache+memory://",
            DATABASE_URL="sqlite:///" + (Path(tmp) / "demo.db").as_posix(),
        )
        from celery.contrib.testing.worker import start_worker
        from fastapi.testclient import TestClient
        from src.api.main_variant_a import app
        from src.database import Base, engine, SessionLocal
        from src.models import User, Product
        from src.worker.celery_app import celery_app

        Base.metadata.create_all(engine)
        with SessionLocal.begin() as session:
            session.add_all([
                User(username="demo", email="demo@example.org", password_hash="!", role="manager"),
                Product(name="Кофе", price=200, category="Напитки"),
            ])
        with start_worker(celery_app, pool="solo", perform_ping_check=False), TestClient(app) as client:
            sale = dict(sale_date="2026-01-15", month="2026-01", revenue="1000.00",
                        cost="600.00", orders_count=5, manager_id=1, product_id=1)
            response = client.post("/sales", json=sale)
            assert response.status_code == 201, response.text
            for _ in range(2):
                queued = client.post("/kpi/recalculate/2026-01")
                assert queued.status_code == 202, queued.text
                task_id = queued.json()["task_id"]
                for attempt in range(100):
                    body = client.get("/tasks/" + task_id).json()
                    if body["status"] in ("SUCCESS", "FAILURE"):
                        break
                    time.sleep(0.1)
                print(task_id, body)
                assert body["status"] == "SUCCESS"
                assert body["result"]["profitability"] == "40.00"
                assert body["result"]["avg_check"] == "200.00"
                assert len(client.get("/kpi").json()) == 4
        engine.dispose()


if __name__ == "__main__":
    main()
