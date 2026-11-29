"""Create / update a Hugging Face Space (Docker SDK + Streamlit) from this folder.

    $env:HF_TOKEN = "hf_..."        # token with WRITE access  (PowerShell)
    python deploy_hf.py YOUR_HF_USERNAME/genai-coding-assistant
    python deploy_hf.py YOUR_HF_USERNAME/genai-coding-assistant --set-token   # also stores HF_TOKEN as Space secret

NOTE: Hugging Face currently requires a paid plan (PRO) to create Docker Spaces.
"""
import argparse
import os
import sys

from huggingface_hub import HfApi

IGNORE = [".venv/*", ".git/*", "tests/*", "**/__pycache__/*", "*.pyc", ".pytest_cache/*",
          ".streamlit/secrets.toml", ".env", "*.zip", "deploy_hf.py", "check_deployment.py"]


def deploy(repo_id: str, token: str, folder: str = ".", set_token: bool = False, api=None) -> str:
    api = api or HfApi(token=token)
    api.create_repo(repo_id=repo_id, repo_type="space", space_sdk="docker", exist_ok=True)
    api.upload_folder(repo_id=repo_id, repo_type="space", folder_path=folder,
                      ignore_patterns=IGNORE, commit_message="Deploy GenAI Coding Assistant")
    if set_token:
        api.add_space_secret(repo_id=repo_id, key="HF_TOKEN", value=token)
    return f"https://huggingface.co/spaces/{repo_id}"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("repo_id", help="username/space-name")
    p.add_argument("--set-token", action="store_true", help="store HF_TOKEN as a Space secret")
    a = p.parse_args()
    tok = os.getenv("HF_TOKEN")
    if not tok:
        sys.exit("Set the HF_TOKEN environment variable to a Hugging Face WRITE token first.")
    try:
        print("Space page:", deploy(a.repo_id, tok, set_token=a.set_token))
        print("Build logs are on the Space page (Logs tab). Live URL: "
              f"https://{a.repo_id.replace('/', '-').replace('_', '-').lower()}.hf.space")
    except Exception as exc:  # noqa: BLE001
        sys.exit(f"Deployment failed: {exc}\nIf it mentions a paid plan, Docker Spaces need HF PRO.")
