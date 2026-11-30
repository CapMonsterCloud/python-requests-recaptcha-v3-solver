import pytest

from v3_params import clamp_score, extract_v3_params, require_api_key

KEY = "6Le0xVgUAAAAAIt20XEB4rVhYOODgTl00d8juDob"


def test_execute_call_gives_key_and_action():
    html = f"""<script src="https://www.google.com/recaptcha/api.js?render={KEY}"></script>
    <script>grecaptcha.execute('{KEY}', {{action: 'login_test'}}).then(t => send(t));</script>"""
    assert extract_v3_params(html) == {"sitekey": KEY, "action": "login_test", "enterprise": False}


def test_render_only_falls_back_to_verify_action():
    html = f'<script src="https://www.google.com/recaptcha/api.js?onload=x&render={KEY}"></script>'
    assert extract_v3_params(html)["action"] == "verify"


def test_enterprise_is_detected():
    html = f"<script>grecaptcha.enterprise.execute(\"{KEY}\", {{ action: \"submit\" }})</script>"
    assert extract_v3_params(html)["enterprise"] is True


def test_missing_key_and_score_bounds():
    with pytest.raises(ValueError, match="sitekey"):
        extract_v3_params("<html></html>")
    assert clamp_score(0.95) == 0.9 and clamp_score(0) == 0.1 and clamp_score(0.33) == 0.3
    with pytest.raises(SystemExit):
        require_api_key({})
