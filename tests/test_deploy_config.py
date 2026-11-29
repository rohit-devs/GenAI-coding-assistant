"""Static checks that catch the most common deployment failures."""
import re
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import check_deployment
import deploy_hf

ROOT = Path(__file__).resolve().parent.parent


def front_matter():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert text.startswith("---\n"), "README must start with Hugging Face YAML front matter"
    block = text.split("---\n", 2)[1]
    return dict(line.split(":", 1) for line in block.strip().splitlines() if ":" in line)


def test_space_front_matter_matches_dockerfile_port():
    fm = {k.strip(): v.strip() for k, v in front_matter().items()}
    assert fm["sdk"] == "docker"
    dockerfile = (ROOT / "Dockerfile").read_text()
    assert f"EXPOSE {fm['app_port']}" in dockerfile
    assert f"--server.port={fm['app_port']}" in dockerfile
    assert "--server.address=0.0.0.0" in dockerfile
    assert "USER user" in dockerfile                      # HF runs as uid 1000


def test_requirements_are_deploy_ready():
    req = (ROOT / "requirements.txt").read_text()
    assert re.search(r"^streamlit==\d+\.\d+\.\d+$", req, re.M), "pin streamlit"
    assert "huggingface_hub" in req
    assert "pytest" not in req and "ollama" not in req    # keep the deploy image small


def test_secrets_never_committed():
    gi = (ROOT / ".gitignore").read_text()
    assert ".streamlit/secrets.toml" in gi and ".env" in gi
    assert not (ROOT / ".streamlit" / "secrets.toml").exists()


def test_entrypoint_and_files_exist():
    for f in ["app.py", "llm.py", "prompts.py", "Dockerfile", "requirements.txt", "README.md", "REPORT.md"]:
        assert (ROOT / f).exists(), f


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"ok" if self.path == "/_stcore/health" else b"<html><title>Streamlit</title></html>"
        self.send_response(200); self.end_headers(); self.wfile.write(body)

    def log_message(self, *a):
        pass


def test_check_deployment_script_against_local_server():
    srv = HTTPServer(("127.0.0.1", 0), _Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    assert check_deployment.check(f"http://127.0.0.1:{srv.server_port}", retries=1, wait=0)
    srv.shutdown()
    assert not check_deployment.check("http://127.0.0.1:9", retries=1, wait=0)


def test_deploy_hf_calls_hub_api_correctly():
    calls = []

    class FakeApi:
        def create_repo(self, **kw): calls.append(("create", kw))
        def upload_folder(self, **kw): calls.append(("upload", kw))
        def add_space_secret(self, **kw): calls.append(("secret", kw))

    url = deploy_hf.deploy("me/app", "hf_tok", set_token=True, api=FakeApi())
    assert url == "https://huggingface.co/spaces/me/app"
    kinds = [c[0] for c in calls]
    assert kinds == ["create", "upload", "secret"]
    assert calls[0][1]["space_sdk"] == "docker" and calls[0][1]["repo_type"] == "space"
    ignore = calls[1][1]["ignore_patterns"]
    assert ".venv/*" in ignore and ".streamlit/secrets.toml" in ignore
