"""9jaLingo LiveKit TTS Plugin

A first-class LiveKit TTS plugin that talks directly to the 9jalingo-openai-server
(/v1/audio/speech) and emits raw PCM frames into the agent session.

Usage in agent.py:
    from naijalingo_tts import NaijaLingoTTS

    tts=NaijaLingoTTS(
        base_url=os.getenv("NAIJALINGO_BASE_URL", "https://www.9jalingo.org/api-documentation"),
        speaker="ada_pcm",
        language="pcm",
    )
"""

from __future__ import annotations

import os
from typing import Optional, List

import httpx
import numpy as np

from livekit.agents import tts
from livekit.agents.types import DEFAULT_API_CONNECT_OPTIONS

# 9jalingo-openai-server sample rate (must match config.py SAMPLE_RATE)
_SAMPLE_RATE = 22050
_NUM_CHANNELS = 1


class NaijaLingoTTS(tts.TTS):
    """LiveKit TTS plugin backed by the 9jalingo-openai-server."""

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str = "https://www.9jalingo.org/api-documentation",
        speaker: str = "ada_pcm",
        language: str = "pcm",
        model: str = "9javox",
        temperature: float = 1.0,
        top_p: float = 0.95,
        repetition_penalty: float = 1.1,
        enable_long_form: bool = True,
        http_timeout: float = 60.0,
    ) -> None:
        """
        Args:
            base_url:           Root URL of the running 9jalingo-openai-server
                                (e.g. "https://www.9jalingo.org/api-documentation").
            api_key:            API key sent as ``Authorization: Bearer <key>``.
            speaker:            Speaker ID (e.g. "ada_pcm", "emeka_ig").
                                The server auto-detects the language from the speaker name.
            language:           Language tag override: "pcm", "ha", "ig", "yo".
                                Only used when *no* speaker is supplied.
            model:              Model alias sent in the request body (default "9javox").
            temperature:        Sampling temperature passed to the generator.
            top_p:              Nucleus sampling threshold.
            repetition_penalty: Repetition penalty for the generator.
            enable_long_form:   Whether the server should auto-chunk long texts.
            http_timeout:       Seconds before an HTTP request times out.
        """
        super().__init__(
            capabilities=tts.TTSCapabilities(streaming=False),
            sample_rate=_SAMPLE_RATE,
            num_channels=_NUM_CHANNELS,
        )

        # Normalise: strip trailing /v1 so we don't double-up when appending the path
        self._base_url = base_url.rstrip("/")
        if self._base_url.endswith("/v1"):
            self._base_url = self._base_url[:-3]

        self._api_key = api_key
        self._speaker = speaker
        self._language = language
        self._model = model
        self._temperature = temperature
        self._top_p = top_p
        self._repetition_penalty = repetition_penalty
        self._enable_long_form = enable_long_form
        self._http_timeout = http_timeout

    # ------------------------------------------------------------------
    # LiveKit TTS interface
    # ------------------------------------------------------------------

    def synthesize(
        self,
        text: str,
        *,
        conn_options=DEFAULT_API_CONNECT_OPTIONS,
    ) -> "NaijaLingoChunkedStream":
        return NaijaLingoChunkedStream(
            tts=self,
            input_text=text,
            conn_options=conn_options,
        )

    @property
    def name(self) -> str:
        return f"9jaLingo-{self._speaker or self._language}"


class NaijaLingoChunkedStream(tts.ChunkedStream):
    """Fetches PCM audio from the 9jalingo-openai-server and emits it."""

    def __init__(
        self,
        *,
        tts: NaijaLingoTTS,
        input_text: str,
        conn_options,
    ) -> None:
        super().__init__(tts=tts, input_text=input_text, conn_options=conn_options)
        self._plugin: NaijaLingoTTS = tts

    async def _run(self, output_emitter: tts.AudioEmitter) -> None:
        """Call /v1/audio/speech, receive raw PCM int16 bytes, and emit them."""
        try:
            payload: dict = {
                "model": self._plugin._model,
                "input": self.input_text,
                "voice": self._plugin._language,
                "response_format": "pcm",
                "temperature": self._plugin._temperature,
                "top_p": self._plugin._top_p,
                "repetition_penalty": self._plugin._repetition_penalty,
                "enable_long_form": self._plugin._enable_long_form,
            }

            # Speaker overrides language detection on the server side
            if self._plugin._speaker:
                payload["speaker"] = self._plugin._speaker

            headers: dict = {"Content-Type": "application/json"}
            if self._plugin._api_key:
                headers["Authorization"] = f"Bearer {self._plugin._api_key}"

            async with httpx.AsyncClient(timeout=self._plugin._http_timeout) as client:
                response = await client.post(
                    f"{self._plugin._base_url}/v1/audio/speech",
                    json=payload,
                    headers=headers,
                )

            if response.status_code != 200:
                raise RuntimeError(
                    f"9jalingo server returned {response.status_code}: {response.text}"
                )

            # Response is raw int16 PCM bytes — convert to float32 for LiveKit
            pcm_bytes = response.content
            audio_int16 = np.frombuffer(pcm_bytes, dtype=np.int16)
            # Re-emit as raw int16 bytes (LiveKit expects int16 PCM)
            audio_bytes = audio_int16.tobytes()

            output_emitter.initialize(
                request_id=str(id(self)),
                sample_rate=_SAMPLE_RATE,
                num_channels=_NUM_CHANNELS,
                mime_type="audio/pcm",
            )
            output_emitter.push(audio_bytes)
            output_emitter.flush()

        except Exception as exc:
            raise RuntimeError(f"NaijaLingoTTS synthesis failed: {exc}") from exc
        finally:
            try:
                output_emitter.end_input()
            except Exception:
                pass
