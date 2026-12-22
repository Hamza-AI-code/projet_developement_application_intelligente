import httpx
import numpy as np
import pytest

from maintai.api.main import app, get_llm_incident
from maintai.rag.index import normaliser


def test_incident_sans_reseau(client):
    url = "/v1/incident"
    body = {"message": "Presse chaude, 85 °C"}
    headers = {"X-API-Key": "test-key"}

    def indisponible(message):
        raise httpx.ConnectError("hors ligne")

    try:
        assert client.post(url, json=body).status_code == 401
        app.dependency_overrides[get_llm_incident] = lambda: lambda _: (
            '{"machine":"presse","symptome":"surchauffe","urgence":2,"temperature_c":85}'
        )
        assert client.post(url, headers=headers, json=body).json()["temperature_c"] == 85
        assert client.post(url, headers=headers, json={"message": ""}).status_code == 422
        app.dependency_overrides[get_llm_incident] = lambda: lambda _: "invalide"
        assert client.post(url, headers=headers, json=body).status_code == 502
        app.dependency_overrides[get_llm_incident] = lambda: indisponible
        assert client.post(url, headers=headers, json=body).status_code == 503
    finally:
        app.dependency_overrides.pop(get_llm_incident, None)


@pytest.mark.parametrize("x", [0, np.inf, np.nan])
def test_vecteur_invalide(x):
    with pytest.raises(ValueError):
        normaliser(np.array([[x, 0.0]]))
