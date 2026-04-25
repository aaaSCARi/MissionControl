import pytest
from unittest.mock import patch, MagicMock


def test_build_twiml_contains_reason():
    from voice.handler import build_twiml
    twiml = build_twiml("task-123", "login required")
    assert "login required" in twiml
    assert "<Record" in twiml
    assert "<Say" in twiml


def test_build_twiml_contains_task_id():
    from voice.handler import build_twiml
    twiml = build_twiml("task-abc", "captcha")
    assert "task-abc" in twiml


def test_build_twiml_is_valid_xml():
    from voice.handler import build_twiml
    twiml = build_twiml("task-xyz", "blocked")
    assert twiml.strip().startswith("<?xml")
    assert "<Response>" in twiml
    assert "</Response>" in twiml


def test_make_call_missing_env_raises():
    from voice.caller import make_call
    with patch.dict("os.environ", {
        "TWILIO_ACCOUNT_SID": "",
        "TWILIO_AUTH_TOKEN": "",
        "TWILIO_PHONE_NUMBER": "",
        "USER_PHONE_NUMBER": "",
        "WEBHOOK_BASE_URL": "",
    }, clear=False):
        with pytest.raises(RuntimeError):
            make_call("task-123", "captcha")
            
def test_transcribe_recording_bad_url():
    with patch("requests.get") as mock_get:
        mock_get.return_value = MagicMock(status_code=404, text="Not Found")
        from voice.handler import transcribe_recording
        with pytest.raises(RuntimeError):
            transcribe_recording("https://fake-url/recording.mp3")


def test_transcribe_recording_calls_requests():
    with patch("requests.get") as mock_get:
        mock_get.return_value = MagicMock(status_code=404, text="Not Found")
        from voice.handler import transcribe_recording
        try:
            transcribe_recording("https://fake-url/recording.mp3")
        except RuntimeError:
            pass
        mock_get.assert_called_once()

def test_build_twiml_different_reasons():
    from voice.handler import build_twiml
    reasons = ["captcha", "login required", "access denied"]
    for reason in reasons:
        twiml = build_twiml("task-123", reason)
        assert reason in twiml
    
    # hyphens get replaced with spaces in the TwiML
    twiml = build_twiml("task-123", "two-factor auth")
    assert "two factor auth" in twiml