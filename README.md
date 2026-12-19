# Free Model Router

A tiny, safety-first router that calls free AI models through one command —
and **refuses to fall back to a paid model, ever**.

Many "free token" tools quietly route to paid models when free quota ends,
or ask you to run an unknown install command. This one does the opposite:
a hard allowlist, keys only from environment variables, and a clear stop
when free quota is exhausted.

## How it works

1. Try **OpenRouter** `openrouter/free` (OpenRouter picks a free model).
2. If rate-limited or down, try **Groq** `openai/gpt-oss-120b` (free plan).
3. Then try **SambaNova** `gpt-oss-120b` (Free Tier, no payment method linked).
4. Then try **Agnes** `agnes-3.0-flash`.
5. If all fail, stop and report. No paid fallback.

```
$ python3 router.py --check
openrouter: model=openrouter/free key_env=OPENROUTER_API_KEY present=no
groq: model=openai/gpt-oss-120b key_env=GROQ_API_KEY present=no
sambanova: model=gpt-oss-120b key_env=SAMBANOVA_API_KEY present=no
agnes: model=agnes-3.0-flash key_env=AGNES_API_KEY present=no
dry-run only: no network call made, no key value shown

$ python3 router.py --ask "hi" --model gpt-5
refused: 'gpt-5' is not on the free allowlist; paid fallback is disabled
```

## Safety rules

- **Allowlist only.** A model must be `openrouter/free`, end with `:free`,
  or be `agnes-3.0-flash` / Groq free-plan `openai/gpt-oss-120b`
  (only safe with no payment method on the Groq account). Anything else is refused before any network call.
- **Keys from environment variables only** (`OPENROUTER_API_KEY`, `GROQ_API_KEY`,
  `SAMBANOVA_API_KEY`, `AGNES_API_KEY`). Keys are never printed, logged, or stored in this repo.
- **No paid fallback.** HTTP 402/429 marks a provider exhausted; the router
  tries the next free provider, then stops.
- **No quota evasion.** One retry per provider per request, no multi-account
  rotation, no hammering. Respect each provider's terms and rate limits.
- **No private data.** Free external models are for drafts, summaries, and
  brainstorming — not personal or confidential data.

## Usage

Requires Python 3.10+. No dependencies (standard library only).

```bash
export OPENROUTER_API_KEY="your-free-key"   # from openrouter.ai
export AGNES_API_KEY="your-free-key"        # optional second provider

python3 router.py --check                   # dry run, no network
python3 router.py --ask "Explain DNS in one sentence."
python3 router.py --ask "Hello" --model some-model:free
python3 router.py --ask "Say OK" --provider openrouter   # test one provider
```

If a provider fails, the router prints a `[warn]` line with the HTTP status
and the provider's short error message (key scrubbed out) before trying the
next free provider — failures are never silent.

## Providers

| Order | Provider | Model | Notes |
|---|---|---|---|
| 1 | [OpenRouter](https://openrouter.ai) | `openrouter/free` | Free models; daily request cap depends on account (50/day tested 2026-12-13) |
| 2 | [Groq](https://groq.com) | `openai/gpt-oss-120b` | Free plan, no card: 100 requests/day when checked 2026-12-18 |
| 3 | [SambaNova](https://cloud.sambanova.ai) | `gpt-oss-120b` | Free Tier, no payment method linked: 20 requests/day and 200,000 tokens/day per model when checked 2026-12-19 |
| 4 | [Agnes AI](https://agnes-ai.com) | `agnes-3.0-flash` | $0 trial model when checked 2026-12-18; cap may change |

Free tiers change often. A model that stops being free must be removed
from the allowlist — that is the point of the allowlist.

## Tests

```bash
python3 -m unittest test_router -v
```

Tests cover the allowlist (paid names refused) and the dry-run check.
They make no network calls and need no keys.

## Roadmap

- [x] Groq free provider (same allowlist rules)
- [ ] Optional Google AI Studio free provider
- [ ] Daily check that listed free models are still free
- [ ] Usage log: time, provider, model, status — never prompts or keys

## License

MIT — see [LICENSE](LICENSE).
