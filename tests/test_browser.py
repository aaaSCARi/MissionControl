from agent.stuck_detector import is_stuck, get_stuck_reason
from agent.browser import create_agent
from agent.llm import ask_gpt

# --- stuck_detector tests ---

def test_is_stuck_captcha():
    assert is_stuck("Please complete the CAPTCHA to continue") == True

def test_is_stuck_login():
    assert is_stuck("You must sign in to continue") == True

def test_is_stuck_clean_page():
    assert is_stuck("Welcome to the homepage, everything looks great!") == False

def test_get_stuck_reason():
    assert get_stuck_reason("CAPTCHA required") == "captcha"

def test_get_stuck_reason_unknown():
    result = get_stuck_reason("totally normal page")
    assert isinstance(result, str)
    assert len(result) > 0

# --- browser agent creation test ---

def test_create_agent_returns_agent():
    agent = create_agent("test task")
    assert agent is not None

# --- llm test ---

def test_ask_gpt_returns_string():
    response = ask_gpt([{"role": "user", "content": "Say the word hello only"}])
    assert isinstance(response, str)
    assert len(response) > 0