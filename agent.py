import os
import json
import asyncio
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# LiveKit credentials from .env
LIVEKIT_URL = os.getenv("LIVEKIT_URL")
LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY")
LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")

print("LIVEKIT_URL:", LIVEKIT_URL)
print("LIVEKIT_API_KEY:", LIVEKIT_API_KEY)
print("LIVEKIT_API_SECRET:", LIVEKIT_API_SECRET)

# LiveKit SDK & Plugins
from livekit.agents import Worker, WorkerOptions
from livekit.plugins import deepgram, cartesia, openai
from urllib.parse import urlparse

# Set OpenAI key for HuggingFace/Mistral
openai.api_key = os.getenv("OPENAI_API_KEY")

# Main assistant logic
async def agent_func(assistant):
    # Plugins
    assistant.llm = openai.LLM(model="mistralai/Mistral-7B-Instruct-v0.1")
    assistant.stt = deepgram.STT(model="nova-2", language="en")
    assistant.tts = cartesia.TTS(voice="a0e382da-1d84-47ca-9264-72b546e8ca2b")  # Default Cartesia voice

    # Call metadata
    metadata = json.loads(assistant.ctx.participant.metadata or "{}")
    name = metadata.get("name", "Customer")
    amount = metadata.get("amount", 100.0)
    due_date = metadata.get("due_date", "2025-05-01")
    service = metadata.get("service", "credit card bill")

    # System prompt
    system_prompt = f"""
You are a debt collection agent for MoneyGlitch Bank. Your goal is to remind {name}
about their overdue payment of ${amount} for {service}, due on {due_date}.

Be polite, professional, and empathetic.

If the user agrees to pay, say:
'Please visit riverlinebank.com/pay or call 1-800-555-1234 to make a payment.'

If they can’t pay, offer:
'We can set up a 3-month payment plan with monthly installments of ${amount/3:.2f}. Would that work for you?'

If they dispute the debt, say:
'Please contact our customer support at support@moneyglitchbank.com.'

Handle interruptions with:
'I’m sorry, I didn’t catch that. Could you please repeat?'
""".strip()

    history = [{"role": "system", "content": system_prompt}]
    transcript = []

    os.makedirs("transcripts", exist_ok=True)
    transcript_file = f"transcripts/{assistant.ctx.room.name}.json"

    greeting = f"Hello, this is Alex from MoneyGlitch Bank. I'm calling about your overdue payment of ${amount} for {service}, due on {due_date}. Am I speaking with {name}?"
    await assistant.say(greeting, allow_interruptions=True)
    history.append({"role": "assistant", "content": greeting})
    transcript.append({"role": "assistant", "content": greeting})

    async for event in assistant:
        if event.is_transcription():
            user_input = event.transcription.text.strip()
            if not user_input:
                continue

            history.append({"role": "user", "content": user_input})
            transcript.append({"role": "user", "content": user_input})

            try:
                response = await assistant.llm.chat(messages=history)
                reply = response.choices[0].message.content
            except Exception as e:
                print("LLM error:", e)
                reply = "I'm sorry, I didn’t catch that. Could you repeat?"

            await assistant.say(reply, allow_interruptions=True)
            history.append({"role": "assistant", "content": reply})
            transcript.append({"role": "assistant", "content": reply})

            with open(transcript_file, "w") as f:
                json.dump(transcript, f, indent=2)

# Entrypoint
if __name__ == "__main__":
    parsed_url = urlparse(LIVEKIT_URL)
    hostname = parsed_url.hostname

    opts = WorkerOptions(
        entrypoint_fnc=agent_func,
        api_key=LIVEKIT_API_KEY,
        api_secret=LIVEKIT_API_SECRET,
        ws_url=LIVEKIT_URL
    )

    worker = Worker(opts)
    loop = asyncio.get_event_loop()
    loop.run_until_complete(worker.run())