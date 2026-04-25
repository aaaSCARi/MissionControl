from browser_use import BrowserSession
from agent.browser import create_agent
from agent.llm import summarize_result
from agent.stuck_detector import is_stuck, get_stuck_reason

MAX_RETRIES = 2

async def run_agent(task: str, voice_callback=None):
    """
    Main agent loop.
    - Runs the browser agent on a task
    - If stuck, calls voice_callback(reason) and waits for a human response
    - Resumes with the human's response injected into the task
    - Stops after MAX_RETRIES stuck events
    """
    print(f"[Agent] Starting task: {task}")

    current_task = task
    retries = 0
    browser_session = BrowserSession(keep_alive=True)
    while retries < MAX_RETRIES:
        agent = create_agent(current_task, browser_session)

        try:
            result = await agent.run()
            print(f"[Agent] ✅ Task completed successfully.")
            print(f"[Agent] Summary: {summarize_result(str(result))}")
            return result

        except Exception as e:
            page_content = str(e)

            if is_stuck(page_content):
                reason = get_stuck_reason(page_content)
                retries += 1
                print(f"[Agent] ⚠️  Stuck detected: '{reason}' (attempt {retries}/{MAX_RETRIES})")

                if retries >= MAX_RETRIES:
                    print(f"[Agent] ❌ Max retries reached. Giving up.")
                    return None

                if voice_callback:
                    print(f"[Agent] 📞 Handing off to voice layer...")
                    human_response = await voice_callback(reason)
                    print(f"[Agent] 💬 Received: '{human_response}'")
                    current_task = f"{current_task}\nAdditional context from user: {human_response}"
                else:
                    print(f"[Agent] ❌ No voice callback set. Stopping.")
                    return None
            else:
                print(f"[Agent] ❌ Unrecoverable error: {page_content}")
                return None

    return None