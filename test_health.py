import asyncio
import sys
from fastapi.testclient import TestClient
from app.main import app

# Because we are using an async session in our health check,
# but the TestClient runs synchronously, we need a slight adjustment
# if there is an issue. But FastAPI handled async dependencies automatically.
client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert data["status"] == "ok", f"Expected ok, got {data}"
    assert data["database"] == "ok", f"Expected db ok, got {data}"
    print("Health check validation PASSED.")
    print("Response payload:", data)

if __name__ == "__main__":
    try:
        test_health()
    except Exception as e:
        print(f"Health check validation FAILED. Error: {e}")
        sys.exit(1)
