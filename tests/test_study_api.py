from fastapi.testclient import TestClient

from setu.api import create_app


class NoDatabaseNeeded:
    pass


def test_study_api_has_explicit_unavailable_state_and_readonly_boundary(monkeypatch, tmp_path):
    monkeypatch.setenv('SETU_STUDIES_DIR', str(tmp_path))
    with TestClient(create_app(store=NoDatabaseNeeded())) as client:
        response = client.get('/api/v1/studies/challenge')
        assert response.status_code == 503
        assert 'not been prepared' in response.json()['detail']
        assert client.post('/api/v1/studies/challenge', json={}).status_code == 405
        assert client.get('/api/v1/studies/arbitrary-file').status_code == 404


def test_study_api_returns_only_the_requested_completed_artifact(monkeypatch, tmp_path):
    monkeypatch.setenv('SETU_STUDIES_DIR', str(tmp_path))
    (tmp_path / 'efficiency.json').write_text('{"results": [{"dimension": 128}]}')
    with TestClient(create_app(store=NoDatabaseNeeded())) as client:
        response = client.get('/api/v1/studies/efficiency')
        assert response.status_code == 200
        assert response.json()['results'][0]['dimension'] == 128
