import asyncio
import sys

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from agent.loop import run_agent
from voice.caller import make_call

async def real_voice_callback(task_id: str):
    async def callback(reason: str) -> str:
        print(f"\n[Voice] Agent is stuck because: '{reason}'")
        make_call(task_id, reason)
        response = input("[Voice] Enter transcription manually (or wait for webhook): ")
        return response
    return callback

async def main():
    task = input("Enter task for the browser agent: ")
    await run_agent(task, voice_callback=await real_voice_callback("cli-test"))

if __name__ == "__main__":
    asyncio.run(main())