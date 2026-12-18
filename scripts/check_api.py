"""Run TaskFlow HTTP checks against an isolated Flask test database."""
import json
import os
import tempfile
from pathlib import Path
from uuid import uuid4


def run_checks():
    with tempfile.TemporaryDirectory() as directory:
        os.environ["TASKFLOW_DATABASE_URI"] = "sqlite:///" + str(Path(directory) / "check.db")
        from backend.app import app
        from backend.models import User
        from backend.seed import seed

        @app.get("/_test/error")
        def test_error():
            raise RuntimeError("Intentional error in isolated API check")

        with app.app_context():
            seed()

        collection = Path(__file__).resolve().parents[1] / "postman" / "TaskFlow.json"
        requests = json.loads(collection.read_text(encoding="utf-8"))["item"]
        variables = {"run": uuid4().hex, "pw": uuid4().hex}
        client = app.test_client()
        for item in requests:
            spec = item["request"]
            path = spec["url"].removeprefix("{{base}}")
            body = spec.get("body", {}).get("raw")
            for key, value in variables.items():
                variable = "{{" + key + "}}"
                path = path.replace(variable, str(value))
                if body:
                    body = body.replace(variable, str(value))
            response = client.open(
                path, method=spec["method"], data=body,
                content_type="application/json" if body else None,
            )
            test = next(event for event in item["event"] if event["listen"] == "test")
            expected = int(test["script"]["exec"][0].split("HTTP ")[1][:3])
            assert response.status_code == expected, (item["name"], expected, response.status_code)
            data = response.get_json() if response.is_json else None
            if spec["url"] == "{{base}}/tasks" and spec["method"] == "GET":
                assert len(data) == 5
            if spec["url"] == "{{base}}/tasks" and spec["method"] == "POST":
                variables["tid"] = data["id"]
            if spec["url"] == "{{base}}/projects" and spec["method"] == "POST":
                variables["pid"] = data["id"]
            if spec["url"].endswith("/auth/register") and expected == 201:
                assert set(data) == {"id", "username"}
            print(f"{item['name']} | {spec['method']} {path} | {response.status_code}")
        with app.app_context():
            user = User.query.filter_by(username="user" + variables["run"]).one()
            assert user.password_hash.startswith(("$2b$", "$2a$"))
            assert user.password_hash != variables["pw"]
        failed = client.get("/_test/error")
        assert failed.status_code == 500
        assert failed.get_json() == {"error": "internal server error"}
        print("HTTP 500: JSON response verified")


if __name__ == "__main__":
    run_checks()
