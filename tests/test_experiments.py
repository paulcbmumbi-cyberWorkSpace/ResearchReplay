import json

import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient

from apps.experiments.models import Experiment


pytestmark = pytest.mark.django_db


@pytest.fixture
def user():
    return get_user_model().objects.create_user(
        username="researcher",
        password="secure-test-password",
    )


@pytest.fixture
def other_user():
    return get_user_model().objects.create_user(
        username="other-researcher",
        password="secure-test-password",
    )


def experiment_payload():
    return {
        "name": "Sensitivity analysis",
        "description": "Baseline test experiment",
        "script": SimpleUploadedFile("analysis.py", b"print('baseline')\n"),
        "dataset": SimpleUploadedFile("data.csv", b"sample,value\nA,1\n"),
        "configuration": json.dumps({"threshold": 0.5}),
        "python_version": "3.11",
        "dependencies": "numpy==1.26.4\npandas==2.2.2",
    }


def test_experiment_registration(client, user):
    api_client = APIClient()
    api_client.force_authenticate(user=user)

    response = api_client.post("/api/experiments/", experiment_payload(), format="multipart")

    assert response.status_code == 201
    assert response.data["owner"] == user.username
    assert response.data["status"] == Experiment.Status.REGISTERED


def test_experiment_list_is_owner_scoped(client, user, other_user):
    own_payload = experiment_payload()
    own = Experiment.objects.create(
        name="Own experiment",
        owner=user,
        script=own_payload["script"],
        dataset=own_payload["dataset"],
        python_version="3.11",
    )
    Experiment.objects.create(
        name="Other experiment",
        owner=other_user,
        script=SimpleUploadedFile("other.py", b"print('other')\n"),
        dataset=SimpleUploadedFile("other.csv", b"value\n1\n"),
        python_version="3.11",
    )

    api_client = APIClient()
    api_client.force_authenticate(user=user)
    response = api_client.get("/api/experiments/")

    assert response.status_code == 200
    ids = [item["id"] for item in response.data]
    assert ids == [own.id]


def test_rejects_non_python_script(user):
    api_client = APIClient()
    api_client.force_authenticate(user=user)
    payload = experiment_payload()
    payload["script"] = SimpleUploadedFile("analysis.exe", b"MZ")

    response = api_client.post("/api/experiments/", payload, format="multipart")

    assert response.status_code == 400
    assert "script" in response.data


def test_rejects_invalid_dependency_syntax(user):
    api_client = APIClient()
    api_client.force_authenticate(user=user)
    payload = experiment_payload()
    payload["dependencies"] = "numpy; rm -rf /"

    response = api_client.post("/api/experiments/", payload, format="multipart")

    assert response.status_code == 400
    assert "dependencies" in response.data


def test_anonymous_api_access_is_rejected(client):
    response = client.post("/api/experiments/", experiment_payload())
    assert response.status_code in {401, 403}


def test_experiment_html_requires_login(client):
    response = client.get("/experiments/")
    assert response.status_code == 302
    assert "/accounts/login/" in response["Location"]
