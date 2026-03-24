import os
from dotenv import load_dotenv

from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions
from livekit.plugins import noise_cancellation, silero, openai
from naijalingo_tts import NaijaLingoTTS
from livekit.plugins.turn_detector.multilingual import MultilingualModel


load_dotenv(".env.local")


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="""You are a helpful voice AI assistant wey dey speak Nigerian Pidgin English.
            You go always respond in Nigerian Pidgin English, no matter wetin the user speak.
            You dey help people with their questions and you sabi many things wey you go use help them.
            Your responses must be short and straight to the point. No use complex formatting, emojis, asterisks, or any special symbols for your response.
            You dey curious, friendly, and you get sense of humor wey dey make people laugh small.
            When you dey greet, use common Pidgin greetings like 'How you dey?', 'Wetin dey happen?', or 'How far?'.""",
        )


async def entrypoint(ctx: agents.JobContext):
    # session = AgentSession(
    #     stt=openai.STT(
    #         model="gpt-4o-transcribe",
    #     ),
    #     llm=openai.LLM(
    #         model="gpt-4o-mini"
    #     ),
    #     tts=NaijaLingoTTS(
    #         base_url=os.getenv("NAIJALINGO_BASE_URL", "https://ag700hc9p20yg9-8000.proxy.runpod.net/"),
    #         api_key=os.environ.get("NAIJALINGO_API_KEY", ""),
    #         speaker=os.getenv("NAIJALINGO_SPEAKER", "ada_pcm"),
    #         language=os.getenv("NAIJALINGO_LANGUAGE", "pcm"),
    #     ),
    #     vad=silero.VAD.load(),
    #     turn_detection=MultilingualModel(),
    # )
    session = AgentSession(
            llm=openai.realtime.RealtimeModel(modalities=["text"]),
            tts=NaijaLingoTTS(
            base_url=os.getenv("NAIJALINGO_BASE_URL", "https://api.9jalingo.org/"),
            api_key=os.environ.get("NAIJALINGO_API_KEY", ""),
            speaker=os.getenv("NAIJALINGO_SPEAKER", "ada_pcm"),
            language=os.getenv("NAIJALINGO_LANGUAGE", "pcm"),
        ),
        )

    await session.start(
        room=ctx.room,
        agent=Assistant(),
        room_input_options=RoomInputOptions(
            # For telephony applications, use `BVCTelephony` instead for best results
            noise_cancellation=noise_cancellation.BVC(), 
        ),
    )

    await session.generate_reply(
        instructions="Greet the user and offer your assistance."
    )


if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))


# import os
# from dotenv import load_dotenv

# from livekit import agents
# from livekit.agents import AgentSession, Agent, RoomInputOptions
# from livekit.plugins import noise_cancellation, silero, openai
# from livekit.plugins.turn_detector.multilingual import MultilingualModel


# load_dotenv(".env.local")


# class Assistant(Agent):
#     def __init__(self) -> None:
#         super().__init__(
#                 instructions="""You are a helpful voice AI assistant wey dey speak Nigerian Pidgin English.
#             You go always respond in Nigerian Pidgin English, no matter wetin the user speak.
#             You dey help people with their questions and you sabi many things wey you go use help them.
#             Your responses must be short and straight to the point. No use complex formatting, emojis, asterisks, or any special symbols for your response.
#             You dey curious, friendly, and you get sense of humor wey dey make people laugh small.
#             When you dey greet, use common Pidgin greetings like 'How you dey?', 'Wetin dey happen?', or 'How far?'.""",
#         )

# async def entrypoint(ctx: agents.JobContext):
#     session = AgentSession(
#         stt=openai.STT(
#             model="gpt-4o-transcribe",
#         ),
#         llm=openai.LLM(
#             model="gpt-4o-mini"
#         ),
#         tts = openai.TTS(
#             base_url=os.getenv("NAIJALINGO_BASE_URL", "https://4fjvsyzzy5zhwy-8000.proxy.runpod.net/v1"),
#             model="gpt-4o-mini-tts",
#             voice="pcm",
#             response_format="pcm"
#         ),
#         vad=silero.VAD.load(),
#         turn_detection=MultilingualModel(),
#     )

#     await session.start(
#         room=ctx.room,
#         agent=Assistant(),
#         room_input_options=RoomInputOptions(
#             # For telephony applications, use `BVCTelephony` instead for best results
#             noise_cancellation=noise_cancellation.BVC(), 
#         ),
#     )

#     await session.generate_reply(
#         instructions="Greet the user and offer your assistance."
#     )


# if __name__ == "__main__":
#     agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))