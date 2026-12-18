# Security

- This project never stores, prints, or logs API keys. Keys are read from
  environment variables at run time only.
- Never commit a `.env` file or a real key. `.gitignore` blocks common cases,
  but check `git status` before every commit.
- The free-model allowlist is a safety feature. Do not weaken it to add a
  paid model "just as a fallback" — that defeats the purpose of the router.
- If you find a way this code could leak a key or spend money, please open
  a GitHub issue describing the problem (without posting any real key).
