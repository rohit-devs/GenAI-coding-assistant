# Assignment 39 – GenAI App Deployment Report

**Author:** Rohit Mohotkar  **App:** GenAI Coding Assistant (Streamlit) – `app.py`, `llm.py`, `prompts.py`

## 1. What was deployed

A Streamlit app that generates, explains, debugs and optimizes code. Because a cloud server cannot reach a local Ollama instance, the app has three interchangeable backends (Hugging Face Inference API, local Ollama, and a no-model Demo mode). A fresh deployment without any secret still serves a working page in Demo mode; adding an `HF_TOKEN` secret switches it to a real model.

## 2. Deployment evidence (fill in after you deploy)

| Item | Streamlit Community Cloud | Hugging Face Spaces |
|---|---|---|
| Repo / Space | `github.com/<user>/genai-coding-assistant` | `huggingface.co/spaces/<user>/genai-coding-assistant` |
| Live URL | `https://<name>.streamlit.app` | `https://<user>-genai-coding-assistant.hf.space` |
| SDK / entry point | `app.py` | Docker (Streamlit), `Dockerfile`, port 8501 |
| `python check_deployment.py <url>` | PASS / FAIL | PASS / FAIL |
| Manual test (open URL, pick task, click Run) | ✔ / ✘ | ✔ / ✘ |
| Screenshot | (attach) | (attach) |

Pre-deployment testing done locally: 19 automated tests (backends, friendly errors, Demo-mode app flow, Space config consistency, deploy script, URL checker) and a live run of the Streamlit server with the same command used in the Dockerfile.

## 3. Platform comparison (Task 3)

*Facts below are from the official docs at the time of writing; free-tier limits change, so re-check before relying on them.*

### 3.1 Streamlit Community Cloud vs Hugging Face Spaces

| | Streamlit Community Cloud | Hugging Face Spaces |
|---|---|---|
| Purpose | Free hosting for Streamlit apps | Hosting for ML demos (Gradio, Docker, static) |
| Source | GitHub repo (auto-redeploys on every push) | Git repo on the Hub (rebuilds on every push) |
| Streamlit support | Native: pick repo + `app.py` | Streamlit SDK was **deprecated Apr 2025**; use the **Docker SDK** + `Dockerfile` |
| Config | `requirements.txt`, `packages.txt`, `.streamlit/` | `README.md` YAML front matter, `Dockerfile`, `app_port` |
| Secrets | Settings → Secrets (TOML, `st.secrets`) | Settings → Secrets (environment variables) |
| Free resources | Shared; roughly 2 CPU cores and up to ~2.7 GB RAM (Feb 2024 docs, may change) | CPU Basic: 2 vCPU, 16 GB RAM, 50 GB non-persistent disk |
| Inactivity | Sleeps after 12 h without traffic | Sleeps after 48 h on free hardware |
| Cost to create | Free | Docker/Gradio Spaces currently **require a paid plan (PRO)**; Static Spaces are free |
| Extras | Simple analytics, GitHub-based workflow | Model/dataset hub integration, GPU upgrades, ZeroGPU, community visibility |

### 3.2 Pros and cons

**Streamlit Community Cloud**
* ✅ Easiest path: connect GitHub, choose `app.py`, deploy in minutes; no Docker.
* ✅ Free, automatic redeploys on `git push`, built-in logs and reboot.
* ❌ Streamlit only; tight shared memory (heavy models will not fit).
* ❌ Sleeps after 12 h; no uptime guarantee; needs admin rights on the GitHub repo.

**Hugging Face Spaces**
* ✅ Much more RAM on free CPU (16 GB), full control through Docker (any framework, system packages).
* ✅ Close to models and datasets; easy upgrade to GPU; good visibility in the ML community.
* ❌ More setup (Dockerfile, front matter, port 8501) and a longer build/debug loop.
* ❌ Creating a Docker Space currently needs a paid plan; free disk is not persistent; sleeps after 48 h.

### 3.3 When to use which

* **Streamlit Community Cloud** – quick prototypes, student/portfolio projects, internal demos, apps that call hosted APIs (like this one) and need little RAM.
* **Hugging Face Spaces** – apps that load Hugging Face models directly, need more memory/GPU, need custom system dependencies (Docker), or that should be discoverable in the ML community.
* **Neither** – production workloads needing an SLA, always-on availability, private data or autoscaling: use a cloud service (Cloud Run, AWS, Azure) or a paid tier.

## 4. Lessons / issues found

1. **Local Ollama cannot be used from a cloud deployment** → added hosted Hugging Face backend plus Demo fallback.
2. **Secrets must never be committed** → `.gitignore` excludes `secrets.toml`/`.env`; tests enforce it; tokens are read from `st.secrets` or environment variables.
3. **HF's Streamlit SDK no longer exists** → configured a Docker Space; test checks that `app_port`, `EXPOSE` and the Streamlit `--server.port` all match (a mismatch is the most common cause of a Space stuck on "Starting").
4. **Free tiers sleep** → `check_deployment.py` retries so it can wake a sleeping app.
5. **Pin dependencies** (`streamlit==1.67.0`) so a platform-side upgrade cannot silently break the app.
