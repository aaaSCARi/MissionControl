from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def ask_gpt(messages: list, model: str = "gpt-4o") -> str:
    """
    Send a list of messages to GPT-4o and return the response text.
    Used for summarizing agent results into human-readable output.
    messages: [{"role": "user"/"assistant"/"system", "content": "..."}]
    """
    response = client.chat.completions.create(
        model=model,
        messages=messages
    )
    return response.choices[0].message.content

def summarize_result(raw_result: str) -> str:
    """
    Takes raw AgentHistoryList output and returns a clean human-readable summary.
    """
    return ask_gpt([
        {"role": "system", "content": "You summarize browser agent results into one clear sentence for the user."},
        {"role": "user", "content": str(raw_result)}
    ])