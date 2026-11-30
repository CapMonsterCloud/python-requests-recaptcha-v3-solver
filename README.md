# reCAPTCHA v3 Solver for Python (requests) with CapMonster Cloud

[![tests](https://github.com/CapMonsterCloud/python-requests-recaptcha-v3-solver/actions/workflows/test.yml/badge.svg)](https://github.com/CapMonsterCloud/python-requests-recaptcha-v3-solver/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A minimal **Python reCAPTCHA v3 solver**: it finds the sitekey and `action` on the page and gets a high-score v3 token from the official [CapMonster Cloud](https://capmonster.cloud/en/recaptcha-v3/?utm_source=github&utm_medium=repo-example&utm_campaign=python-requests-recaptcha-v3&utm_content=intro) Python SDK. No browser is required. Use it for forms and APIs you own or are allowed to automate that check reCAPTCHA v3 scores.

## What this example does

1. Downloads the page with `requests` and extracts the sitekey from `api.js?render=...` or `grecaptcha.execute(...)`.
2. Reads the `action` name the page uses (for example `login` or `submit`) and detects reCAPTCHA Enterprise.
3. Requests a token with `RecaptchaV3ProxylessRequest`, `minScore` and `pageAction`.
4. Prints the token and, if you pass `--post-url`, sends it to your endpoint.

By default it runs on the public demo page `lessons.zennolab.com`.

## Requirements

- Python 3.9+
- A CapMonster Cloud API key (see [Get an API key](#get-an-api-key))

## Quick start

```bash
git clone https://github.com/CapMonsterCloud/python-requests-recaptcha-v3-solver.git
cd python-requests-recaptcha-v3-solver
pip install -r requirements.txt

export CAPMONSTER_API_KEY=your_key        # Windows: set CAPMONSTER_API_KEY=your_key
python examples/solve_recaptcha_v3.py
python examples/solve_recaptcha_v3.py --url https://your-site.example/login --min-score 0.7 \
    --post-url https://your-site.example/api/login
```

Tests (offline):

```bash
pytest -q
```

## How it works

- **v3 has no widget.** There is nothing to click and usually no `data-sitekey`. `extract_v3_params()` reads the key from the `render=` parameter of `api.js` or from the first argument of `grecaptcha.execute()`.
- **The action must match.** The site's backend compares the `action` inside the token with what it expects. The script takes the action from the page code and lets you override it with `--action` when it is built dynamically.
- **Score is a request, not a guarantee.** `minScore` (0.1–0.9, clamped by `clamp_score()`) asks for a token with at least that score. Start at 0.7; 0.9 is slower and rarely needed.
- **Enterprise switch.** If the page loads `enterprise.js` or calls `grecaptcha.enterprise`, the request is sent with `isEnterprise=True`.

## Common errors

| Symptom | Cause and fix |
|---|---|
| `ValueError: reCAPTCHA v3 sitekey not found` | The script is loaded from a bundle. Search the JS files for `execute(` and pass the page that contains it, or read the key in DevTools. |
| Backend returns `action-mismatch` or similar | The action differs from the one in the token. Pass the exact value with `--action`. |
| Token works once, then the site asks again | v3 tokens are single-use and live about 2 minutes. Request a new token per submission. |
| Low score reported by the site | Increase `--min-score`, keep the same User-Agent and cookies when submitting. |
| `[ERROR_ZERO_BALANCE]` / `[ERROR_KEY_DOES_NOT_EXIST]` | Top up the balance or check the API key. |

## Get an API key

This example needs a CapMonster Cloud account and API key. Register and get the key on the [reCAPTCHA v3 solver page](https://capmonster.cloud/en/recaptcha-v3/?utm_source=github&utm_medium=repo-example&utm_campaign=python-requests-recaptcha-v3&utm_content=cta). There you will also find pricing and the API description.

## Responsible use

Use this code only with websites you own or are explicitly permitted to automate. Follow their terms of service and applicable laws, and keep your API key secret.

## Links

- Python SDK: [CapMonster Cloud Python SDK](https://github.com/CapMonsterCloud/capmonster-python-captcha-solver)
- reCAPTCHA v3 solving with CapMonster Cloud: [capmonster.cloud/en/recaptcha-v3](https://capmonster.cloud/en/recaptcha-v3/?utm_source=github&utm_medium=repo-example&utm_campaign=python-requests-recaptcha-v3&utm_content=links)
