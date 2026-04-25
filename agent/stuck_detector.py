from agent.llm import ask_gpt

STUCK_KEYWORDS = [
    "login required",
    "sign in to continue",
    "enter your password",
    "enter your email",
    "invalid credentials",
    "could not log in",
    "unable to sign in",
    "need credentials",
    "without valid credentials",
    "missing credentials",
    "credentials were not provided",
    "lacked account login",
    "captcha",
    "verify you are human",
    "i am not a robot",
    "unusual traffic",
    "two-factor",
    "verification code",
    "phone number required",
    "fill out this form",
    "access denied",
    "403 forbidden",
    "blocked",
]

def is_stuck(page_content: str) -> bool:
    """
    Two-tier stuck detection:
    1. Fast keyword matching.
    2. LLM semantic fallback.
    """
    lowered = page_content.lower()
    if any(keyword in lowered for keyword in STUCK_KEYWORDS):
        return True

    prompt = [
        {"role": "system", "content": "You are an expert at identifying web interaction barriers."},
        {"role": "user", "content": f"Analyze the following page content and determine if the user is facing a CAPTCHA, login wall, or access restriction. Reply only with 'TRUE' or 'FALSE'.\n\nContent: {page_content[:2000]}"}
    ]
    response = ask_gpt(prompt).strip().upper()
    return "TRUE" in response

def is_task_blocked(summary: str) -> bool:
    """
    Uses LLM to check if a completed task summary indicates the agent
    was blocked by auth, access, or missing context — not a true success.
    """
    prompt = [
        {
            "role": "system",
            "content": "You determine if a browser agent task truly succeeded or was blocked by authentication, missing credentials, or access restrictions. Reply only with 'TRUE' if blocked or 'FALSE' if genuinely successful.",
        },
        {"role": "user", "content": f"Task summary: {summary}"},
    ]
    response = ask_gpt(prompt).strip().upper()
    return "TRUE" in response

def get_stuck_reason(page_content: str) -> str:
    """
    Returns a human-readable reason for why the agent is stuck.
    """
    lowered = page_content.lower()
    for keyword in STUCK_KEYWORDS:
        if keyword in lowered:
            return keyword
    prompt = [
        {
            "role": "system",
            "content": "You identify why a browser agent is unable to proceed.",
        },
        {
            "role": "user",
            "content": f"Describe the barrier on this page in 3-5 words (e.g., 'Cloudflare Verification' or 'Account Suspension').\n\nContent: {page_content[:1500]}",
        },
    ]

    return ask_gpt(prompt).strip()