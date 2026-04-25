from browser_use import Agent, BrowserSession
from browser_use.llm import ChatOpenAI
from dotenv import load_dotenv
import os

load_dotenv()

EXTRA_INSTRUCTIONS = (
    "IMPORTANT RULES:\n"
    "- When the user provides login credentials, use them IMMEDIATELY. "
    "Do NOT wait for confirmation, do NOT ask for permission — just fill the form and click submit.\n"
    "- Once you are logged in (you see a username in the header or a dashboard), "
    "report success with the done action IMMEDIATELY. Do not log out or switch accounts.\n"
    "- Never log out of an account unless explicitly asked to.\n"
    "- Be decisive and efficient: avoid unnecessary wait actions.\n"
    "- If credentials are provided in the task, the user has already given consent."
)


def create_agent(task: str, browser_session: BrowserSession = None) -> Agent:
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        api_key=os.getenv("OPENAI_API_KEY")
    )

    agent = Agent(
        task=task,
        llm=llm,
        browser_session=browser_session,
        extend_system_message=EXTRA_INSTRUCTIONS,
    )

    return agent