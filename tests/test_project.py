import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_health_endpoint(client):
    response = client.get(reverse("health"))
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "ResearchReplay"}


def test_dashboard(client):
    response = client.get(reverse("dashboard"))
    assert response.status_code == 200
    assert b"Phase 2" in response.content
    assert b"Not implemented" in response.content
