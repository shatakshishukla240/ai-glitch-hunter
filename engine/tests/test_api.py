from fastapi.testclient import TestClient

from glitch_hunter.api import app
from glitch_hunter.faults import generate_fault

client = TestClient(app)


def upload(content):
    return client.post("/analyze", files={"file": ("data.csv", content, "text/csv")})


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_analyzes_fault_file():
    df, truth = generate_fault("motor")
    response = upload(df.to_csv(index=False))
    assert response.status_code == 200
    assert response.json()["candidates"][0]["signal"] == truth["first_signal"]


def test_rejects_bad_file():
    assert upload("a,b\n1,2\n").status_code == 400