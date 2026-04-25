import os
import requests
import tempfile
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

_openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

WEBHOOK_BASE_URL   = os.getenv("WEBHOOK_BASE_URL")
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN  = os.getenv("TWILIO_AUTH_TOKEN")


def build_twiml(task_id: str, stuck_reason: str) -> str:
    spoken_reason = stuck_reason.replace("_", " ").replace("-", " ").strip()
    transcribe_url = f"{WEBHOOK_BASE_URL}/voice/transcribe/{task_id}"

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say voice="Polly.Joanna">
        Hello! Your AI browser agent needs your help.
        It is currently stuck because of the following issue:
        {spoken_reason}.
        Please speak your response clearly after the beep.
        Press any key or stay silent for 5 seconds to finish.
    </Say>
    <Record
        action="{transcribe_url}"
        method="POST"
        maxLength="120"
        timeout="5"
        playBeep="true"
        transcribe="false"
    />
    <Say voice="Polly.Joanna">
        We did not receive a recording. Goodbye.
    </Say>
</Response>"""


def transcribe_recording(recording_url: str) -> str:
    mp3_url = recording_url if recording_url.endswith(".mp3") else recording_url + ".mp3"

    print(f"[Voice] 🎙️  Downloading recording: {mp3_url}")

    response = requests.get(
        mp3_url,
        auth=(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN),
        timeout=30,
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"[Voice] Failed to download recording — HTTP {response.status_code}: {response.text}"
        )

    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
        tmp.write(response.content)
        tmp_path = tmp.name

    print(f"[Voice] 🔊 Transcribing audio ({len(response.content) // 1024} KB)…")

    with open(tmp_path, "rb") as audio_file:
        transcript = _openai_client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            response_format="text",
        )

    result = transcript.strip() if isinstance(transcript, str) else transcript.text.strip()
    print(f"[Voice] ✅ Transcription: '{result}'")
    return result