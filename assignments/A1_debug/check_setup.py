"""Check that this laptop can run the assignment (run it BEFORE the network is switched off).

    python check_setup.py
"""
import sys
import time


def main() -> int:
    ok = True
    print(f"python {sys.version.split()[0]}", "OK" if sys.version_info >= (3, 10) else "NEED 3.10+")
    ok &= sys.version_info >= (3, 10)
    try:
        import numpy  # noqa: F401
        import requests
    except ImportError as exc:
        print("missing package:", exc.name, "-> pip install -r requirements.txt")
        return 1
    from docassist import config
    try:
        tags = requests.get(f"{config.OLLAMA_URL}/api/tags", timeout=5).json()
    except Exception as exc:  # noqa: BLE001
        print(f"Ollama not reachable at {config.OLLAMA_URL}: {exc}")
        return 1
    names = {m["name"] for m in tags.get("models", [])}
    for model in (config.EMBED_MODEL, config.CHAT_MODEL):
        present = model in names or f"{model}:latest" in names
        print(f"model {model:<24}", "OK" if present else f"MISSING -> ollama pull {model}")
        ok &= present
    if ok:
        t = time.time()
        r = requests.post(f"{config.OLLAMA_URL}/api/embed",
                          json={"model": config.EMBED_MODEL, "input": ["test"]}, timeout=300)
        print(f"embedding test {'OK' if r.status_code == 200 else 'FAILED'} ({time.time() - t:.1f}s)")
        ok &= r.status_code == 200
    print("READY" if ok else "NOT READY: fix the lines above")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
