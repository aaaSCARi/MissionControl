import asyncio
import sys

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from api.state import get_task, update_task, append_log
from agent.loop import run_agent
from agent.llm import summarize_result
from agent.stuck_detector import STUCK_KEYWORDS, is_task_blocked, get_stuck_reason
from voice.caller import make_call


def make_voice_callback(task_id: str):
    async def voice_callback(reason: str) -> str:
        update_task(task_id, status="stuck", stuck_reason=reason)
        append_log(task_id, f"⚠️ Stuck: {reason}. Calling user…")

        try:
            call_sid = make_call(task_id, reason)
            append_log(task_id, f"📞 Outbound call placed — SID: {call_sid}")
        except Exception as exc:
            append_log(task_id, f"❌ Failed to place call: {exc}. Waiting for manual input…")

        while True:
            task = get_task(task_id)
            if task and task["human_response"]:
                response = task["human_response"]
                update_task(task_id, human_response=None, status="running", stuck_reason=None)
                append_log(task_id, f"✅ Response received: \"{response}\"")
                return response
            await asyncio.sleep(1)

    return voice_callback


async def run_task_background(task_id: str, task_input: str):
    update_task(task_id, status="running")
    append_log(task_id, f"🚀 Starting task: {task_input}")

    current_task = task_input
    max_retries = 3
    retries = 0

    while retries < max_retries:
        try:
            result = await run_agent(current_task, voice_callback=make_voice_callback(task_id))

            if result:
                result_str = str(result)
                summary = summarize_result(result_str)
                summary_lower = summary.lower()
                keyword_hit = any(k in summary_lower for k in STUCK_KEYWORDS)

                if keyword_hit or is_task_blocked(summary):
                    reason = get_stuck_reason(summary)
                    retries += 1
                    append_log(task_id, f"⚠️ Agent blocked: {reason} (attempt {retries}/{max_retries})")

                    if retries >= max_retries:
                        update_task(task_id, status="failed")
                        append_log(task_id, "❌ Max retries reached.")
                        return

                    cb = make_voice_callback(task_id)
                    human_response = await cb(reason)
                    current_task = f"{current_task}\nAdditional context from user: {human_response}"
                else:
                    update_task(task_id, status="completed", result=summary)
                    append_log(task_id, f"✅ Task completed: {summary}")
                    return
            else:
                update_task(task_id, status="failed")
                append_log(task_id, "❌ Task failed or max retries reached.")
                return

        except Exception as e:
            update_task(task_id, status="failed")
            append_log(task_id, f"❌ Unexpected error: {str(e)}")
            return