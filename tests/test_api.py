
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from api.database import Base, get_db
from api.main import app
from api import models
from reviewer.schemas import ReviewResult


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Create a temporary test database.
    database_path = tmp_path / "test.db"

    test_engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    Base.metadata.create_all(bind=test_engine)

    # Override the application's database dependency.
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    # Redirect source storage to the temporary test directory.
    def fake_save_source(review_id, source_text):
        source_path = tmp_path / f"review_{review_id}.txt"
        source_path.write_text(source_text, encoding="utf-8")
        return str(source_path)

    monkeypatch.setattr("api.main.save_source", fake_save_source)

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_review(client, monkeypatch):
    # Prepare a predictable AI review response.
    mock_review = ReviewResult(
        file="example.py",
        overall_assessment="Needs improvement",
        findings=[
            {
                "id": "F001",
                "category": "correctness",
                "severity": "high",
                "claim": "Potential division by zero",
                "explanation": "The denominator is not validated.",
                "evidence": "return total / count",
            }
        ],
    )

    # Replace the real LLM call with our predictable response.
    monkeypatch.setattr(
        "api.main.review_source",
        lambda **kwargs: mock_review,
    )

    response = client.post(
        "/review",
        json={
            "file_name": "example.py",
            "source_text": "return total / count",
        },
    )

    assert response.status_code == 200
    assert response.json()["file"] == "example.py"
    assert len(response.json()["findings"]) == 1
    assert response.json()["findings"][0]["id"] == "F001"

    # Verify that the review was actually persisted.
    history_response = client.get("/reviews")

    assert history_response.status_code == 200
    assert len(history_response.json()) == 1
    assert history_response.json()[0]["file_name"] == "example.py"
    assert history_response.json()[0]["findings"][0]["finding_id"] == "F001"


def test_get_review_source(client, monkeypatch):
    mock_review = ReviewResult(
        file="example.py",
        overall_assessment="Needs improvement",
        findings=[],
    )

    monkeypatch.setattr(
        "api.main.review_source",
        lambda **kwargs: mock_review,
    )

    source_code = "def calculate():\n    return 10 / 0\n"

    create_response = client.post(
        "/review",
        json={
            "file_name": "example.py",
            "source_text": source_code,
        },
    )

    assert create_response.status_code == 200

    review_id = client.get("/reviews").json()[0]["id"]

    response = client.get(f"/reviews/{review_id}/source")

    assert response.status_code == 200
    assert response.json()["review_id"] == review_id
    assert response.json()["file_name"] == "example.py"
    assert response.json()["source_text"] == source_code


def test_compare_reviews(client, monkeypatch):
    older_review = ReviewResult(
        file="example.py",
        overall_assessment="Needs improvement",
        findings=[
            {
                "id": "F001",
                "category": "correctness",
                "severity": "high",
                "claim": "Division by zero",
                "explanation": "The denominator is not validated.",
                "evidence": "return total / count",
            },
            {
                "id": "F002",
                "category": "code_quality",
                "severity": "low",
                "claim": "Unused variable",
                "explanation": "A variable is declared but never used.",
                "evidence": "unused = 10",
            },
        ],
    )

    newer_review = ReviewResult(
        file="example.py",
        overall_assessment="Some improvements needed",
        findings=[
            {
                "id": "F001",
                "category": "correctness",
                "severity": "high",
                "claim": "Division by zero",
                "explanation": "The denominator is not validated.",
                "evidence": "return total / count",
            },
            {
                "id": "F003",
                "category": "performance",
                "severity": "medium",
                "claim": "Repeated database query",
                "explanation": "The query executes unnecessarily.",
                "evidence": "db.query(User).all()",
            },
        ],
    )

    reviews = iter([older_review, newer_review])

    monkeypatch.setattr(
        "api.main.review_source",
        lambda **kwargs: next(reviews),
    )

    # Create the older review.
    older_response = client.post(
        "/review",
        json={
            "file_name": "example.py",
            "source_text": "older source",
        },
    )

    # Create the newer review.
    newer_response = client.post(
        "/review",
        json={
            "file_name": "example.py",
            "source_text": "newer source",
        },
    )

    assert older_response.status_code == 200
    assert newer_response.status_code == 200

    history = client.get("/reviews").json()

    older_id = next(
        review["id"] for review in history
        if review["overall_assessment"] == "Needs improvement"
    )

    newer_id = next(
        review["id"] for review in history
        if review["overall_assessment"] == "Some improvements needed"
    )

    response = client.get(
        f"/reviews/{newer_id}/compare/{older_id}"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["resolved_count"] == 1
    assert result["new_count"] == 1
    assert result["unchanged_count"] == 1

def test_review_value_error_returns_422(client, monkeypatch):
    def raise_value_error(**kwargs):
        raise ValueError("Invalid source code")

    monkeypatch.setattr(
        "api.main.review_source",
        raise_value_error,
    )

    response = client.post(
        "/review",
        json={
            "file_name": "example.py",
            "source_text": "invalid code",
        },
    )

    assert response.status_code == 422


def test_review_runtime_error_returns_502(client, monkeypatch):
    def raise_runtime_error(**kwargs):
        raise RuntimeError("Review service unavailable")

    monkeypatch.setattr(
        "api.main.review_source",
        raise_runtime_error,
    )

    response = client.post(
        "/review",
        json={
            "file_name": "example.py",
            "source_text": "print('hello')",
        },
    )

    assert response.status_code == 502

def test_get_review_source_not_found(client):
    response = client.get("/reviews/9999/source")

    assert response.status_code == 404


def test_compare_reviews_not_found(client):
    response = client.get("/reviews/9999/compare/9998")

    assert response.status_code == 404