"""GenAI Coding Assistant - deployable Streamlit app (Streamlit Cloud + Hugging Face Spaces)."""
import os

import streamlit as st

from llm import (BACKENDS, DEFAULT_HF_MODEL, DEFAULT_OLLAMA_MODEL, DEMO, BackendError,
                 default_backend_name, make_backend)
from prompts import LANGUAGE_TAGS, TEMPLATES, build_system_prompt, build_user_prompt

st.set_page_config(page_title="GenAI Coding Assistant", page_icon="💻", layout="wide")


def secret(name: str, default: str = "") -> str:
    """Read from Streamlit secrets (Streamlit Cloud) or env vars (HF Space / local)."""
    try:
        value = st.secrets[name]
    except Exception:  # no secrets file / key missing
        value = os.getenv(name, default)
    return str(value) if value else default


HF_TOKEN = secret("HF_TOKEN")
PLATFORM = "Hugging Face Spaces" if os.getenv("SPACE_ID") else "Streamlit Cloud / local"

st.title("💻 GenAI Coding Assistant")
st.caption(f"Generate, explain, debug and optimize code · running on: **{PLATFORM}**")

if "history" not in st.session_state:
    st.session_state.history = []

with st.sidebar:
    st.header("Settings")
    default = default_backend_name(HF_TOKEN)
    backend_name = st.selectbox("Backend", BACKENDS, index=BACKENDS.index(default))
    hf_model = st.text_input("HF model", secret("HF_MODEL", DEFAULT_HF_MODEL)) \
        if backend_name.startswith("Hugging") else DEFAULT_HF_MODEL
    ollama_model = st.text_input("Ollama model", DEFAULT_OLLAMA_MODEL) \
        if backend_name.startswith("Ollama") else DEFAULT_OLLAMA_MODEL
    language = st.selectbox("Language", list(LANGUAGE_TAGS))
    temperature = st.slider("Temperature", 0.0, 1.0, 0.2, 0.05)
    if st.button("Clear history"):
        st.session_state.history = []
        st.rerun()

if backend_name == DEMO:
    st.info("Demo mode: no AI model connected, answers are a fixed example. "
            "Add an `HF_TOKEN` secret (or run locally with Ollama) for real answers.")

task = st.selectbox("Task type", list(TEMPLATES))
user_input = st.text_area("Your code or prompt", height=220)
error_text = st.text_area("Error message / traceback (optional)", height=90) if task == "Debug Code" else ""

if st.button("Run", type="primary"):
    if not user_input.strip():
        st.warning("Please enter some code or a prompt first.")
    else:
        messages = [{"role": "system", "content": build_system_prompt(language)},
                    {"role": "user", "content": build_user_prompt(task, user_input, language, error_text)}]
        try:
            backend = make_backend(backend_name, hf_token=HF_TOKEN, hf_model=hf_model,
                                   ollama_model=ollama_model, temperature=temperature)
            st.subheader(f"Result: {task}")
            output = st.write_stream(backend.stream(messages))
            st.session_state.history.append({"task": task, "input": user_input, "output": output})
            st.download_button("⬇️ Download response (.md)", output, file_name="response.md")
        except BackendError as exc:
            st.error(str(exc))

if st.session_state.history:
    st.divider()
    st.subheader("History")
    for item in reversed(st.session_state.history):
        with st.expander(f"{item['task']}: {item['input'][:60]!r}"):
            st.markdown(item["output"])
