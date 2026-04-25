import threading
from flask import Flask, request, Response, jsonify
from voice.handler import build_twiml, transcribe_recording
from api.state import get_task, update_task, append_log

app = Flask(__name__)
_transcription_lock = threading.Lock()


@app.route("/voice/twiml/<task_id>", methods=["GET", "POST"])
def twiml_response(task_id: str):
    task = get_task(task_id)
    if not task:
        xml = """<?xml version="1.0" encoding="UTF-8"?>
<Response><Say>Task not found. Goodbye.</Say><Hangup/></Response>"""
        return Response(xml, mimetype="text/xml", status=404)

    stuck_reason = task.get("stuck_reason") or "an unknown issue"
    twiml_xml = build_twiml(task_id, stuck_reason)
    append_log(task_id, "📞 User's phone is ringing…")
    return Response(twiml_xml, mimetype="text/xml")


def _twiml_say_hangup(message: str) -> Response:
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say voice="Polly.Joanna">{message}</Say>
    <Hangup/>
</Response>"""
    return Response(xml, mimetype="text/xml")


@app.route("/voice/transcribe/<task_id>", methods=["POST"])
def transcribe_response(task_id: str):
    recording_url      = request.form.get("RecordingUrl", "")
    recording_duration = request.form.get("RecordingDuration", "?")
    call_status        = request.form.get("CallStatus", "unknown")

    print(f"[Webhook] Recording received — task={task_id} duration={recording_duration}s status={call_status}")

    task = get_task(task_id)
    if not task:
        return _twiml_say_hangup("Task not found. Goodbye.")

    if not recording_url:
        append_log(task_id, "⚠️ Twilio callback received but no RecordingUrl present.")
        return _twiml_say_hangup("No recording was received. Goodbye.")

    with _transcription_lock:
        if task.get("human_response"):
            return _twiml_say_hangup("Your response was already received. Thank you. Goodbye.")

        try:
            append_log(task_id, f"🎙️  Received recording ({recording_duration}s). Transcribing…")
            transcription = transcribe_recording(recording_url)

            if not transcription:
                append_log(task_id, "⚠️ Transcription came back empty.")
                return _twiml_say_hangup("We could not understand your recording. Please try again. Goodbye.")

            update_task(task_id, human_response=transcription)
            append_log(task_id, f"💬 User said: \"{transcription}\"")
            return _twiml_say_hangup("Thank you! Your response has been recorded. The agent will continue working on your task. Goodbye.")

        except Exception as exc:
            error_msg = f"Transcription failed: {exc}"
            append_log(task_id, f"❌ {error_msg}")
            return _twiml_say_hangup("Sorry, something went wrong processing your recording. Goodbye.")


@app.route("/voice/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "voice-webhook"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=True)