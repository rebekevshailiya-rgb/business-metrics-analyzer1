import time
import httpx


def main():
    with httpx.Client(base_url="http://127.0.0.1:8000", trust_env=False) as client:
        response = client.post("/kpi/recalculate/2026-01")
        response.raise_for_status()
        assert response.status_code == 202
        task_id = response.json()["task_id"]
        print("task_id:", task_id)
        for _ in range(60):
            response = client.get(f"/tasks/{task_id}")
            response.raise_for_status()
            body = response.json()
            print(body)
            if body["status"] == "SUCCESS":
                return
            if body["status"] == "FAILURE":
                raise RuntimeError(f"Ошибка задачи: {task_id}")
            time.sleep(0.5)
        raise TimeoutError("Задача не завершилась за 30 секунд")


if __name__ == "__main__":
    main()
