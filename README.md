---
title: GenAI Coding Assistant
emoji: 💻
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 8501
pinned: false
license: mit
short_description: Generate, explain, debug and optimize code with an LLM
---

# Assignment 39 – GenAI App Deployment (Streamlit Cloud + Hugging Face Spaces)

**Author:** Rohit Mohotkar

A Streamlit coding assistant (generate / explain / debug / optimize code) built to be **deployed**.
The same code runs on Streamlit Community Cloud, Hugging Face Spaces and locally.

> The block at the top of this file is Hugging Face Space configuration (`sdk: docker`, `app_port: 8501`). GitHub just shows it as a small table.

## Why three backends?
A cloud server cannot reach Ollama on your laptop, so the app chooses a backend in the sidebar (`llm.py`):

| Backend | Where it works | Needs |
|---|---|---|
| **Hugging Face Inference** (default when a token exists) | cloud + local | `HF_TOKEN` secret |
| **Ollama** (e.g. `codellama:7b`) | only on your own machine | `ollama serve` + `requirements-local.txt` |
| **Demo** (default without a token) | everywhere | nothing – returns a fixed example, so the live URL always works |

## 0. Run locally first (PowerShell)
```powershell
cd GenAI-Task39
python -m venv .venv
.\.venv\Scripts\Activate.ps1          # if blocked: Set-ExecutionPolicy -Scope Process Bypass
pip install -r requirements-dev.txt
python -m pytest -q                   # tests
streamlit run app.py                  # http://localhost:8501  (Demo mode until you add a token)
```
Real answers locally: either `$env:HF_TOKEN="hf_..."` before `streamlit run app.py`, or install Ollama, run `ollama pull codellama:7b`, `pip install -r requirements-local.txt`, and pick the Ollama backend.

Create the free token at https://huggingface.co/settings/tokens (type **Read** is enough for inference; use **Write** for `deploy_hf.py`). Never commit it.

## Task 1 – Streamlit Community Cloud
```powershell
# 1. Push to GitHub (create an EMPTY public repo named genai-coding-assistant on github.com first)
git init
git add .
git commit -m "GenAI coding assistant"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/genai-coding-assistant.git
git push -u origin main
```
2. Go to https://share.streamlit.io → sign in with GitHub → **Create app** → pick the repo, branch `main`, main file `app.py` → **Deploy**.
3. *(Optional, for real AI answers)* App → **Settings → Secrets** and paste: `HF_TOKEN = "hf_..."`.
4. Test the live URL:
```powershell
python check_deployment.py https://YOUR-APP.streamlit.app
```
then open it, choose a task, click **Run**. Note: free apps sleep after ~12 h without traffic; the first visit wakes them.

## Task 2 – Hugging Face Spaces
Hugging Face **removed the built-in "Streamlit" SDK (April 2025)**: Streamlit apps are now created with the **Docker SDK** and a `Dockerfile` (included). The `README.md` front matter above is the Space configuration.
**Check before you start:** HF's docs currently say *Docker Spaces require a paid plan (PRO) to create*. Open https://huggingface.co/new-space and see whether Docker is selectable on your account.

**Option A – upload via script**
```powershell
$env:HF_TOKEN = "hf_...WRITE_TOKEN..."
python deploy_hf.py YOUR_HF_USERNAME/genai-coding-assistant --set-token
```
**Option B – git push**
```powershell
git remote add hf https://huggingface.co/spaces/YOUR_HF_USERNAME/genai-coding-assistant
git push hf main
```
**Option C – web UI:** New Space → SDK **Docker** → Blank → create → *Files → Upload files* (everything except `.venv`, `tests`).

Then: Space → **Settings → Variables and secrets → New secret** `HF_TOKEN`. Watch the **Logs** tab until the status is *Running*, and test:
```powershell
python check_deployment.py https://YOUR_HF_USERNAME-genai-coding-assistant.hf.space
```
Free Spaces sleep after about 48 h of inactivity.

## Task 3 – Platform comparison
See **REPORT.md**.

## Files
```
app.py  llm.py  prompts.py          application
Dockerfile  README.md               Hugging Face Space (Docker) + config
requirements.txt                    deploy dependencies (pinned streamlit)
.streamlit/                         config.toml, secrets.toml.example
deploy_hf.py  check_deployment.py   deployment helpers
tests/  requirements-dev.txt  requirements-local.txt  REPORT.md
```
