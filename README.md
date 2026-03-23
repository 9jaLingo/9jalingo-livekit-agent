# Voice AI Agent with 9jaLingo TTS

A real-time voice AI assistant built with LiveKit Agents framework, featuring speech-to-text, language processing, and text-to-speech capabilities in Nigerian languages (Hausa, Igbo, Yoruba, Pidgin).

## Features

- **Speech-to-Text**: OpenAI `gpt-4o-transcribe` (Google STT also supported — see [Configuration](#stt-configuration))
- **Language Model**: OpenAI GPT-4o-mini for natural conversation
- **Text-to-Speech**: Custom 9jaLingo TTS server (`naijalingo_tts.py`) — Nigerian-language first, OpenAI-compatible API
- **Voice Activity Detection**: Silero VAD for accurate speech detection
- **Turn Detection**: Multilingual turn detection for natural conversations
- **Noise Cancellation**: Background voice cancellation (BVC) for clear audio

## Prerequisites

- Python ≥ 3.10
- [uv](https://docs.astral.sh/uv/) package manager
- LiveKit Cloud account ([sign up for free](https://cloud.livekit.io/))
- API keys for:
  - LiveKit (API key, secret, and URL)
  - OpenAI (for STT + LLM)
  - *(Optional)* Google Cloud credentials if using Google STT

## Installation

### 1. Install LiveKit CLI

**macOS:**
```bash
brew install livekit-cli
```

**Linux:**
```bash
curl -sSL https://get.livekit.io/cli | bash
```

**Windows:**
```bash
winget install LiveKit.LiveKitCLI
```

Then authenticate with LiveKit Cloud:
```bash
lk cloud auth
```

### 2. Clone and Setup

```bash
git clone git@github.com:9jalingo/livekit-agent.git
cd livekit-agent
```

### 3. Install Dependencies

```bash
uv sync
```

This will install all required dependencies from [pyproject.toml](pyproject.toml):
- `livekit-agents` with OpenAI, Silero, and turn-detector plugins
- `livekit-plugins-noise-cancellation` for audio processing
- `python-dotenv` for environment variable management
- `httpx` + `numpy` for the 9jaLingo TTS plugin

### 4. Configure Environment Variables

Create a `.env.local` file in the project root with the following variables:

```env
LIVEKIT_API_KEY=your_livekit_api_key
LIVEKIT_API_SECRET=your_livekit_api_secret
LIVEKIT_URL=wss://your-project.livekit.cloud

OPENAI_API_KEY=your_openai_api_key

# 9jaLingo TTS server
NAIJALINGO_BASE_URL=https://www.9jalingo.org/api-documentation
NAIJALINGO_SPEAKER=ada_pcm
NAIJALINGO_LANGUAGE=pcm
```

**Quick setup with LiveKit CLI:**
```bash
lk app env -w
```

This automatically generates LiveKit credentials in `.env.local`.

### 5. Download Model Files

Download required model files (VAD, turn detection, etc.):

```bash
uv run agent.py download-files
```

## Usage

### Development Mode

```bash
uv run agent.py dev
```

This starts the agent and connects it to your LiveKit server. You can interact with it via:
- [LiveKit Agents Playground](https://cloud.livekit.io/projects/p_/agents)
- Your own web/mobile frontend
- Telephony integration

### Console Mode

Test the agent locally in your terminal without LiveKit connection:

```bash
uv run agent.py console
```

### Production Mode

```bash
uv run agent.py start
```

## Configuration

### Custom TTS Server

This project uses `naijalingo_tts.py` — a first-class LiveKit TTS plugin that calls your 9jaLingo TTS server directly at `/v1/audio/speech`, returning raw PCM audio at 22050 Hz.

**Environment variables:**

| Variable | Default | Description |
|---|---|---|
| `NAIJALINGO_BASE_URL` | `https://www.9jalingo.org/api-documentation` | Root URL of the 9jaLingo server (with or without `/v1`) |
| `NAIJALINGO_SPEAKER` | `ada_pcm` | Speaker ID — language is auto-detected from the name |
| `NAIJALINGO_LANGUAGE` | `pcm` | Language tag fallback: `pcm`, `ha`, `ig`, `yo` |

**To use the TTS server:**
1. Ensure the 9jaLingo server is running at the URL above
2. Set the env vars in `.env.local`
3. The server auto-selects the language from the `speaker` name

### STT Configuration

The agent currently uses **OpenAI** for speech-to-text:

```python
stt=openai.STT(model="gpt-4o-transcribe")
```

**To switch to Google STT**, install the plugin and update `agent.py`:

```bash
uv add livekit-agents[google]
```

```python
from livekit.plugins import google

stt=google.STT(
    languages=["en-NG", "en-US"],   # Nigerian English first
    model="latest_long",
)
```

Google STT supports more languages out of the box and may perform better for accented or multilingual speech.

### Audio Models Summary

| Component | Current |
|---|---|
| STT | OpenAI `gpt-4o-transcribe` |
| LLM | OpenAI GPT-4o-mini |
| TTS | 9jaLingo TTS server (`naijalingo_tts.py`) |
| VAD | Silero |
| Turn Detection | Multilingual model |
| Noise Cancellation | BVC |

## Telephony Applications

For telephony use cases, switch to `BVCTelephony`:

```python
room_input_options=RoomInputOptions(
    noise_cancellation=noise_cancellation.BVCTelephony(),
)
```

## Deployment

### Deploy to LiveKit Cloud

```bash
lk agent create
```

This command will:
- Automatically generate `Dockerfile`, `.dockerignore`, and `livekit.toml` configuration files
- Register your agent with your LiveKit Cloud project
- Deploy the containerized agent to the cloud

**Prerequisites for deployment:**
- LiveKit CLI authenticated with your cloud account (`lk cloud auth`)
- All environment variables configured in your LiveKit Cloud project settings

After deployment, your agent will be available through the [LiveKit Agents Playground](https://cloud.livekit.io/projects/p_/agents) or your own web/mobile applications.

**Note:** For self-hosted production environments, refer to the [LiveKit documentation](https://docs.livekit.io/agents/).

## Resources

- [LiveKit Agents Documentation](https://docs.livekit.io/agents/)
- [LiveKit Cloud Console](https://cloud.livekit.io/)
- [OpenAI API Documentation](https://platform.openai.com/docs/)
- [Google STT Documentation](https://cloud.google.com/speech-to-text/docs)

## Troubleshooting

**Agent won't start:**
- Verify all environment variables are set correctly in `.env.local`
- Ensure model files are downloaded: `uv run agent.py download-files`
- Check that your API keys are valid

**No audio in/out:**
- Verify your microphone/speaker permissions
- Check LiveKit room configuration
- Ensure noise cancellation is properly configured

**TTS not working:**
- Ensure your 9jaLingo TTS server is running (`uv run server.py` in `9jalingo-openai-server`)
- Check `NAIJALINGO_BASE_URL` points to the correct host/port
- Run `curl $NAIJALINGO_BASE_URL/v1/health` to verify the server is up

## License

Apache 2. See [LICENSE](LICENSE) file for details.
