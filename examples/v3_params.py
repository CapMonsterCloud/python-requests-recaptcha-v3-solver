"""Extract reCAPTCHA v3 parameters (sitekey and action) from page HTML and inline scripts."""
from __future__ import annotations

import os
import re

DEMO_URL = "https://lessons.zennolab.com/captchas/recaptcha/v3.php?level=beta"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

_RENDER = re.compile(r"recaptcha/(?:api|enterprise)\.js\?[^\"'>]*render=([\w-]{40})")
_EXECUTE = re.compile(r"grecaptcha(?:\.enterprise)?\.execute\(\s*['\"]([\w-]{40})['\"]\s*,\s*\{\s*action\s*:\s*['\"]([^'\"]+)['\"]")


def extract_v3_params(html: str) -> dict:
    """Return {'sitekey', 'action', 'enterprise'}; action falls back to 'verify' if the page hides it."""
    execute = _EXECUTE.search(html)
    render = _RENDER.search(html)
    sitekey = (execute.group(1) if execute else None) or (render.group(1) if render else None)
    if not sitekey:
        raise ValueError("reCAPTCHA v3 sitekey not found: no api.js?render=... and no grecaptcha.execute(...)")
    return {"sitekey": sitekey,
            "action": execute.group(2) if execute else "verify",
            "enterprise": "recaptcha/enterprise.js" in html or "grecaptcha.enterprise" in html}


def clamp_score(value: float) -> float:
    """CapMonster Cloud accepts minScore between 0.1 and 0.9."""
    return round(min(0.9, max(0.1, value)), 1)


def require_api_key(env: dict | None = None) -> str:
    key = ((os.environ if env is None else env).get("CAPMONSTER_API_KEY") or "").strip()
    if not key:
        raise SystemExit("CAPMONSTER_API_KEY is not set. Export it first, e.g. export CAPMONSTER_API_KEY=your_key")
    return key
