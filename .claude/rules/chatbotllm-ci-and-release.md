---
description: ChatbotLLM CI pitfalls and release flow (owner decisions, Dec 2026)
---

# CI and release rules for ChatbotLLM

Read `AGENTS.md` §6 (Git), §8 (owner decisions) and §9 (CI pitfalls) first; this file only adds how to reproduce and what to verify.

## Release flow (owner, 2026-12-08)

- Finish the whole batch, merge all branches/PRs to `main` without waiting for CI, push once with **one new tag per batch**, then wait for GitHub CI on the tag.
- `ci.yml` runs only on `v*` tags and `workflow_dispatch`. Pushes to `main` and PRs run no CI, so run floor-guard, gitleaks and the relevant tests locally first.
- Cloud sessions often get HTTP 403 on tag push, but the tag may still land: check `git ls-remote --tags origin` before asking the owner to tag on their Mac. Never move a published tag; fix with a new patch tag.
- Pushing directly to `main`, or any tag, needs the owner's typed approval in the thread. A decision-card tap or a relayed approval is not enough. Force-push is blocked: add commits instead of amending.
- After any change under `.claude/`, `skills/`, `agents/`, `.agent*/`, `.gemini/`, `.opencode/` run `python3 scripts/dev/ai_tooling_lock.py write` and commit `ai-tooling.lock` with it (CI runs `check`).

## Reproduce CI failures locally

- Semgrep strict parse errors: `uv tool install --python 3.12 semgrep==1.124.0 --with 'setuptools<81'`, then `semgrep scan --config <any ts rule> --strict --json -o out.json src` and read `errors` in the JSON. If `semgrep.dev` is blocked, use a local no-op rule with `--metrics=off --strict`. Usual cause: a plain JSX string attribute containing `&`; write `attr={"…&…"}`.
- Gitleaks: `gitleaks dir . --redact --no-banner` scans the whole tree. Build fake secrets at runtime (string concatenation). GitGuardian also flags `record_password_spray("<literal>")`; pass values through variables.
- floor-guard: `node scripts/floor-guard.mjs --base origin/main`. No new `# type: ignore`, `# noqa`, `# pragma: no cover`, `eslint-disable`. `assertion-removed` matches removed `expect` lines literally. Never add a `CONSTRAINTS.md` exception without the owner's explicit approval.
- Backend integration tests in the cloud: start `dockerd`, run `pgvector/pgvector:0.8.7-pg16` (port 55432, db/user/password `test`) and `redis:7-alpine` (port 56379) directly (`docker-compose.test.yml` builds fail there), then `bash scripts/dev/setup_venv.sh --only backend`. ASGI test peer is `127.0.0.1` (a trusted proxy): tests expecting an IP auto-block must send a public `X-Real-IP`. The block threshold key is `security.progressive_block.thresholds.rate_limit`.
- Frontend tests (Vitest, Playwright) need the owner's Mac (node_modules are macOS-native). Cloud UI check without the real stack: `npx vite --port 5199` in `src/frontend` plus Playwright with `page.route("**/api/**")` mocks and `executablePath: /usr/bin/google-chrome`.

## Do not re-add

Public `/about` and `/faculties` pages (removed 2026-12-07); the large "Khuyến nghị bảo mật" box (replaced by `SecurityNotificationBell`).
