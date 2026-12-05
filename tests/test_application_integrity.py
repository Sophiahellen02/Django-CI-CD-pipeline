"""Exercise the public application contracts after repository migration."""
import pytest
from rest_framework.test import APIClient


def test_openapi_exposes_original_profile_api():
    response = APIClient().get('/schema/', HTTP_ACCEPT='application/vnd.oai.openapi+json')
    assert response.status_code == 200
    schema = response.json()
    assert schema['openapi'].startswith('3.')
    assert 'get' in schema['paths']['/users/']
    assert 'put' in schema['paths']['/users/{id}/']


def test_swagger_is_available():
    response = APIClient().get('/swagger/')
    assert response.status_code == 200
    assert b'/schema/' in response.content


@pytest.mark.django_db
def test_token_auth_works_with_fresh_database(django_user_model):
    django_user_model.objects.create_user(username='migration-user', password='migration-test-password')
    response = APIClient().post('/api/token-auth/', {
        'username': 'migration-user', 'password': 'migration-test-password',
    })
    assert response.status_code == 200
    assert len(response.json()['token']) == 40


@pytest.mark.django_db
def test_profile_creation_remains_disallowed():
    response = APIClient().post('/users/', {}, format='json')
    assert response.status_code == 405
