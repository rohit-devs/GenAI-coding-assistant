"""Test a live (or local) Streamlit URL.  Usage:  python check_deployment.py https://your-app.streamlit.app
Checks: (1) /_stcore/health returns 'ok'  (2) home page loads and looks like Streamlit.
(The Streamlit UI itself is rendered in the browser, so also open the URL and click Run once.)
"""
import sys
import time
import urllib.request


def get(url: str, timeout: int = 30):
    req = urllib.request.Request(url, headers={"User-Agent": "deploy-check/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read().decode("utf-8", "replace")


def check(base: str, retries: int = 5, wait: float = 5.0) -> bool:
    base = base.rstrip("/")
    ok = True
    for name, path, expect in [("health endpoint", "/_stcore/health", "ok"),
                               ("home page", "/", "streamlit")]:
        for attempt in range(1, retries + 1):  # sleeping apps need a moment to wake up
            try:
                status, body = get(base + path)
                passed = status == 200 and expect in body.lower()
                break
            except Exception as exc:  # noqa: BLE001
                passed, status, body = False, str(exc), ""
                time.sleep(wait if attempt < retries else 0)
        print(f"[{'PASS' if passed else 'FAIL'}] {name}: {base + path} -> {status}")
        ok &= passed
    return ok


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: python check_deployment.py <url> [<url> ...]")
    results = [check(u) for u in sys.argv[1:]]
    sys.exit(0 if all(results) else 1)
