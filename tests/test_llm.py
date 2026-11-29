from types import SimpleNamespace as NS

import pytest

import llm
from llm import (DEMO, HF, BackendError, DemoBackend, HuggingFaceBackend, OllamaBackend,
                 default_backend_name, make_backend)

MSGS = [{"role": "system", "content": "s"}, {"role": "user", "content": "TASK: Write code\nREQUEST: primes"}]


class FakeHF:
    def __init__(self, fail=None):
        self.fail, self.kwargs = fail, None

    def chat_completion(self, **kw):
        self.kwargs = kw
        if self.fail:
            raise RuntimeError(self.fail)
        if kw.get("stream"):
            return iter([NS(choices=[NS(delta=NS(content="Hel"))]), NS(choices=[]),
                         NS(choices=[NS(delta=NS(content="lo"))])])
        return NS(choices=[NS(message=NS(content="Hello"))])


def test_default_backend_depends_on_token():
    assert default_backend_name("") == DEMO and default_backend_name("hf_x") == HF


def test_demo_backend_works_offline_and_streams_same_text():
    b = DemoBackend()
    assert "Demo mode" in b.complete(MSGS)
    assert "".join(b.stream(MSGS)) == b.complete(MSGS)


def test_hf_requires_token():
    with pytest.raises(BackendError, match="HF_TOKEN"):
        HuggingFaceBackend("")


def test_hf_complete_and_stream():
    c = FakeHF()
    b = HuggingFaceBackend("t", "m", client=c)
    assert b.complete(MSGS) == "Hello"
    assert "".join(b.stream(MSGS)) == "Hello"
    assert c.kwargs["temperature"] == 0.2 and c.kwargs["messages"] == MSGS


@pytest.mark.parametrize("msg,expect", [("401 Unauthorized", "token"), ("429 rate limit", "rate limit"),
                                        ("404 not found", "not available"), ("boom", "failed")])
def test_hf_friendly_errors(msg, expect):
    b = HuggingFaceBackend("t", "m", client=FakeHF(fail=msg))
    with pytest.raises(BackendError, match=expect):
        b.complete(MSGS)
    with pytest.raises(BackendError, match=expect):
        list(b.stream(MSGS))


def test_ollama_backend_explains_cloud_limitation():
    class Down:
        def chat(self, **kw):
            raise ConnectionError("refused")
    with pytest.raises(BackendError, match="same machine"):
        OllamaBackend(client=Down()).complete(MSGS)


def test_make_backend():
    assert isinstance(make_backend(DEMO), DemoBackend)
    with pytest.raises(BackendError):
        make_backend("nope")
    with pytest.raises(BackendError, match="HF_TOKEN"):
        make_backend(HF, hf_token="")
