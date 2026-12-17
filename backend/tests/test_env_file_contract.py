from pathlib import Path

from app.core.config import resolve_env_files

ROOT = Path(__file__).resolve().parents[2]


def test_backend_and_frontend_env_examples_exist():
    local_backend = (ROOT / "backend/.env.local.example").read_text(encoding="utf-8")
    online_backend = (ROOT / "backend/.env.online.example").read_text(encoding="utf-8")
    local_frontend = (ROOT / "frontend/.env.local.example").read_text(encoding="utf-8")
    online_frontend = (ROOT / "frontend/.env.online.example").read_text(encoding="utf-8")

    assert "ENVIRONMENT=development" in local_backend
    assert "127.0.0.1:15432" in local_backend
    assert "redis://127.0.0.1:6379/0" in local_backend
    assert "ENVIRONMENT=production" in online_backend
    assert "@postgres:5432" in online_backend
    assert "ALLOWED_ORIGINS=https://staging.d35tldblw1992n.amplifyapp.com" in online_backend
    assert "http://localhost:8000/graphql" in local_frontend
    assert "NEXT_PUBLIC_GRAPHQL_ENDPOINT=https://13-202-125-195.sslip.io/graphql" in online_frontend
    assert "NEXT_PUBLIC_GRAPHQL_URL=https://13-202-125-195.sslip.io/graphql" in online_frontend


def test_resolve_env_files_defaults_to_local_profile(monkeypatch):
    monkeypatch.setenv("PF_LOAD_ENV_FILES", "1")
    monkeypatch.delenv("PF_ENV", raising=False)
    files = resolve_env_files()
    assert all(not path.endswith(".env.online") for path in files)
    local_backend = ROOT / "backend/.env.local"
    if local_backend.is_file():
        assert str(local_backend.resolve()) in files


def test_resolve_env_files_online_profile(monkeypatch):
    monkeypatch.setenv("PF_LOAD_ENV_FILES", "1")
    monkeypatch.setenv("PF_ENV", "online")
    files = resolve_env_files()
    assert all(not path.endswith(".env.local") for path in files)
    online_backend = ROOT / "backend/.env.online"
    if online_backend.is_file():
        assert str(online_backend.resolve()) in files
