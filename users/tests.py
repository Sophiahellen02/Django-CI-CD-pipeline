import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from users.models import UserProfileExample


@pytest.fixture
def profile(db):
    user = get_user_model().objects.create_user(username="aluno", password="senha-segura")
    return UserProfileExample.objects.create(
        user=user, address="Rua A", phone_number="123456789", birth_date="2000-01-01"
    )


def test_health_reports_version(settings):
    settings.DEPLOY_VERSION = "abc123"
    response = APIClient().get("/health/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "message": "Versão 4 — atualização via CI/CD!", "version": "abc123"}
    assert "no-store" in response["Cache-Control"]


def test_home_shows_deployed_version_and_message(settings):
    settings.DEPLOY_VERSION = "abc123def456"
    response = APIClient().get("/")
    assert response.status_code == 200
    content = response.content.decode()
    assert "abc123def456" in content
    assert "Versão 4 — atualização via CI/CD!" in content
    assert "GitHub Actions" in content
    assert "no-store" in response["Cache-Control"]


def test_health_rejects_post():
    response = APIClient().post("/health/", {})
    assert response.status_code == 405


@pytest.mark.django_db
def test_profile_list_contains_existing_profile(profile):
    response = APIClient().get("/users/")
    assert response.status_code == 200
    assert response.json()[0]["address"] == "Rua A"


@pytest.mark.django_db
def test_profile_update_persists(profile):
    payload = {
        "address": "Rua B", "phone_number": "123456789",
        "birth_date": "2000-01-01", "user": profile.user_id,
    }
    response = APIClient().put(f"/users/{profile.pk}/", payload)
    assert response.status_code == 200
    profile.refresh_from_db()
    assert profile.address == "Rua B"


@pytest.mark.django_db
def test_invalid_profile_update_preserves_data(profile):
    response = APIClient().put(f"/users/{profile.pk}/", {"address": ""})
    assert response.status_code == 400
    profile.refresh_from_db()
    assert profile.address == "Rua A"
