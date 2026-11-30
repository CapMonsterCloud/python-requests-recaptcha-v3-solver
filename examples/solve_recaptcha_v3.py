"""Solve reCAPTCHA v3 in Python (requests, no browser) with the CapMonster Cloud SDK.

Usage:
    export CAPMONSTER_API_KEY=your_key
    python examples/solve_recaptcha_v3.py
    python examples/solve_recaptcha_v3.py --url https://your-site/login --min-score 0.7 \
        --post-url https://your-site/api/login --token-field g-recaptcha-response
"""
from __future__ import annotations

import argparse
import asyncio

import requests
from capmonstercloudclient import CapMonsterClient, ClientOptions
from capmonstercloudclient.requests import RecaptchaV3ProxylessRequest

from v3_params import DEMO_URL, UA, clamp_score, extract_v3_params, require_api_key


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--url", default=DEMO_URL)
    p.add_argument("--action", default=None, help="override the action found on the page")
    p.add_argument("--min-score", type=float, default=0.7)
    p.add_argument("--post-url", default=None, help="endpoint that expects the token")
    p.add_argument("--token-field", default="g-recaptcha-response")
    a = p.parse_args()

    session = requests.Session()
    session.headers["User-Agent"] = UA
    page = session.get(a.url, timeout=30)
    page.raise_for_status()
    params = extract_v3_params(page.text)
    action = a.action or params["action"]
    print(f"sitekey: {params['sitekey']}  action: {action}  enterprise: {params['enterprise']}")

    client = CapMonsterClient(options=ClientOptions(api_key=require_api_key()))
    solution = asyncio.run(client.solve_captcha(RecaptchaV3ProxylessRequest(
        websiteUrl=page.url, websiteKey=params["sitekey"], minScore=clamp_score(a.min_score),
        pageAction=action, isEnterprise=params["enterprise"])))
    token = solution["gRecaptchaResponse"]
    print(f"token: {token[:32]}... ({len(token)} chars)")

    if a.post_url:
        resp = session.post(a.post_url, data={a.token_field: token}, headers={"Referer": page.url}, timeout=30)
        print(f"submitted: HTTP {resp.status_code}")


if __name__ == "__main__":
    main()
