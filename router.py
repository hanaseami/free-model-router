#!/usr/bin/env python3
"""Clean free-model router (dry-run prototype).

Safety: allowlist of free models only, keys from environment variables,
no paid fallback, no key values ever printed or logged.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

PROVIDERS = [
    {
        "name": "openrouter",
        "base_url": "https://openrouter.ai/api/v1",
        "model": "openrouter/free",
        "key_env": "OPENROUTER_API_KEY",
    },
    {
        # Free plan only: never add a payment method to this account,
        # or this model becomes paid. Separate key, easy to delete.
        "name": "groq",
        "base_url": "https://api.groq.com/openai/v1",
        "model": "openai/gpt-oss-120b",
        "key_env": "GROQ_API_KEY",
    },
    {
        # Free Tier only: never link a payment method to this account,
        # or this model becomes paid. Separate key, easy to delete.
        "name": "sambanova",
        "base_url": "https://api.sambanova.ai/v1",
        "model": "gpt-oss-120b",
        "key_env": "SAMBANOVA_API_KEY",
    },
    {
        "name": "agnes",
        "base_url": "https://apihub.agnes-ai.com/v1",
        "model": "agnes-3.0-flash",
        "key_env": "AGNES_API_KEY",
    },
]

FREE_EXACT = {"openrouter/free", "agnes-3.0-flash",
              "openai/gpt-oss-120b",  # groq free plan only, no card on file
              "gpt-oss-120b"}  # sambanova free tier only, no payment linked


def is_free_model(model: str) -> bool:
    return model in FREE_EXACT or model.endswith(":free")


def check() -> int:
    for p in PROVIDERS:
        present = bool(os.environ.get(p["key_env"]))
        print(f"{p['name']}: model={p['model']} key_env={p['key_env']} "
              f"present={'yes' if present else 'no'}")
    print("dry-run only: no network call made, no key value shown")
    return 0


def _error_detail(e: urllib.error.HTTPError, key: str) -> str:
    """Short provider error message, with the key scrubbed out."""
    try:
        raw = e.read().decode("utf-8", "replace")
    except Exception:
        return ""
    try:
        msg = json.loads(raw).get("error", {}).get("message", "")
    except Exception:
        msg = raw
    msg = " ".join(str(msg).split())[:200]
    if key:
        msg = msg.replace(key, "[key]")
    return f" - {msg}" if msg else ""


def ask(prompt: str, model_override: str | None,
        provider: str | None = None) -> int:
    if model_override and not is_free_model(model_override):
        print(f"refused: '{model_override}' is not on the free allowlist; "
              "paid fallback is disabled", file=sys.stderr)
        return 2
    errors = []
    providers = [p for p in PROVIDERS
                 if provider is None or p["name"] == provider]
    for p in providers:
        model = model_override or p["model"]
        if not is_free_model(model):
            err = f"{p['name']}: model not free, skipped"
            print(f"[warn] {err}", file=sys.stderr)
            errors.append(err)
            continue
        key = os.environ.get(p["key_env"])
        if not key:
            err = f"{p['name']}: {p['key_env']} not set"
            print(f"[warn] {err}", file=sys.stderr)
            errors.append(err)
            continue
        body = json.dumps({
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 512,
        }).encode()
        req = urllib.request.Request(
            p["base_url"] + "/chat/completions",
            data=body,
            headers={"Content-Type": "application/json",
                     "Accept": "application/json",
                     "User-Agent": "free-model-router/1.0 (+https://github.com/hanaseami/free-model-router)",
                     "Authorization": f"Bearer {key}"},
        )
        start = time.time()
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.load(resp)
            text = data["choices"][0]["message"]["content"]
            print(f"[{p['name']} / {model} / {time.time()-start:.1f}s]")
            print(text)
            return 0
        except urllib.error.HTTPError as e:
            err = f"{p['name']}: HTTP {e.code}{_error_detail(e, key)}"
            print(f"[warn] {err} (trying next free provider)",
                  file=sys.stderr)
            errors.append(err)
        except Exception as e:  # timeout, DNS, bad JSON
            err = f"{p['name']}: {type(e).__name__}"
            print(f"[warn] {err} (trying next free provider)",
                  file=sys.stderr)
            errors.append(err)
    print("all free providers failed: " + "; ".join(errors), file=sys.stderr)
    return 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true",
                    help="show provider/key presence, no network")
    ap.add_argument("--ask", metavar="PROMPT", help="ask the free models")
    ap.add_argument("--model", help="override model (free allowlist only)")
    ap.add_argument("--provider", choices=[p["name"] for p in PROVIDERS],
                    help="test only this provider")
    args = ap.parse_args()
    if args.check:
        return check()
    if args.ask:
        return ask(args.ask, args.model, args.provider)
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
