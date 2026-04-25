import os
from twilio.rest import Client
from dotenv import load_dotenv

load_dotenv()

def make_call(task_id: str, stuck_reason: str) -> str:
    TWILIO_ACCOUNT_SID = os.environ.get("TWILIO_ACCOUNT_SID")
    TWILIO_AUTH_TOKEN  = os.environ.get("TWILIO_AUTH_TOKEN")
    TWILIO_PHONE_FROM  = os.environ.get("TWILIO_PHONE_NUMBER")
    USER_PHONE_TO      = os.environ.get("USER_PHONE_NUMBER")
    WEBHOOK_BASE_URL   = os.environ.get("WEBHOOK_BASE_URL")

    for var_name, var_val in [
        ("TWILIO_ACCOUNT_SID", TWILIO_ACCOUNT_SID),
        ("TWILIO_AUTH_TOKEN",  TWILIO_AUTH_TOKEN),
        ("TWILIO_PHONE_NUMBER", TWILIO_PHONE_FROM),
        ("USER_PHONE_NUMBER",  USER_PHONE_TO),
        ("WEBHOOK_BASE_URL",   WEBHOOK_BASE_URL),
    ]:
        if not var_val:
            raise RuntimeError(f"[Voice] Missing environment variable: {var_name}")

    client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    twiml_url = f"{WEBHOOK_BASE_URL}/voice/twiml/{task_id}"

    print(f"[Voice] 📞 Calling {USER_PHONE_TO} for task {task_id} — reason: {stuck_reason}")
    call = client.calls.create(
        to=USER_PHONE_TO,
        from_=TWILIO_PHONE_FROM,
        url=twiml_url,
        method="GET",
    )
    print(f"[Voice] 📲 Call initiated — SID: {call.sid}")
    return call.sid