from streamlit.testing.v1 import AppTest


def by_label(elements, label):
    return next(e for e in elements if e.label == label)


def test_app_runs_in_demo_mode_without_secrets(monkeypatch):
    """Simulates a fresh deployment with no HF_TOKEN: the live URL must still work."""
    monkeypatch.delenv("HF_TOKEN", raising=False)
    at = AppTest.from_file("../app.py", default_timeout=30).run()
    assert not at.exception
    assert by_label(at.selectbox, "Backend").value == "Demo (no AI model)"
    assert any("Demo mode" in i.value for i in at.info)

    by_label(at.button, "Run").click().run()
    assert at.warning                                           # empty input

    by_label(at.text_area, "Your code or prompt").set_value("Write a function to check primes")
    by_label(at.button, "Run").click().run()
    assert not at.exception and not at.error
    assert "is_prime" in at.session_state["history"][0]["output"]


def test_token_in_env_switches_default_to_hf(monkeypatch):
    monkeypatch.setenv("HF_TOKEN", "hf_dummy")
    at = AppTest.from_file("../app.py", default_timeout=30).run()
    assert by_label(at.selectbox, "Backend").value == "Hugging Face Inference (cloud)"


def test_hf_failure_is_shown_as_error_not_crash(monkeypatch):
    monkeypatch.setenv("HF_TOKEN", "hf_invalid")
    import llm

    class Bad:
        def chat_completion(self, **kw):
            raise RuntimeError("401 Unauthorized")
    monkeypatch.setattr(llm.HuggingFaceBackend, "__init__",
                        lambda self, token, model="m", temperature=0.2, max_tokens=1, client=None:
                        (setattr(self, "client", Bad()), setattr(self, "model", model),
                         setattr(self, "temperature", temperature), setattr(self, "max_tokens", max_tokens)) and None)
    at = AppTest.from_file("../app.py", default_timeout=30).run()
    by_label(at.text_area, "Your code or prompt").set_value("x")
    by_label(at.button, "Run").click().run()
    assert not at.exception and at.error and "token" in at.error[0].value.lower()
