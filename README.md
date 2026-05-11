# Whisper AI FastAPI WebSocket Transcription

AI-powered real-time speech transcription app with Whisper AI, FastAPI WebSockets, live audio streaming, and speech-to-text voice recognition.

## Screenshots

### Live Transcription Interface
![Live Transcription - Conversation View](screenshots/screenshot-conversation.png)

### Model Manager
![Live Transcription - Model Manager](screenshots/screenshot-model-manager.png)

## Features

- **Real-time Transcription**: Stream audio via WebSocket and get live speech-to-text results
- **Whisper AI Models**: Powered by faster-whisper — tiny, base, small, medium, large-v3
- **GPU Acceleration**: CUDA support for fast, low-latency transcription
- **Model Manager UI**: Download, delete, and set default models from the browser
- **Voice Activity Detection**: Built-in VAD filter to suppress silence
- **Dual Audio Sources**: Capture from microphone or system audio
- **Session Stats**: Track turns, segments, language, and duration in real time
- **Single-Page UI**: Embedded SPA — no separate frontend build needed

## Quick Start

### Using Docker (Recommended)

1. Copy the environment file:
```bash
cp .env.example .env
```

2. Edit `.env` and set your secret keys:
```env
SESSION_SECRET_KEY=your-secure-session-key
MODEL_MANAGER_SECRET=your-secure-manager-key
```

3. Start the container:
```bash
docker-compose up -d
```

4. Open the UI at `http://localhost:8010`

### Manual Installation

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Copy and configure environment:
```bash
cp .env.example .env
# Edit .env with your settings
```

4. Run the server:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8010
```

## API Endpoints

### Health Check
```
GET /health
```
Returns system status and available models.

### Model Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/models` | List all models |
| `GET` | `/models/{name}` | Get model info |
| `POST` | `/models/download` | Download a model |
| `DELETE` | `/models/{name}` | Delete a model |
| `POST` | `/models/default` | Set default model |

Model management endpoints require the `X-Manager-Secret` header.

### WebSocket Transcription

**Endpoint:** `ws://host:port/ws/transcribe`

**1. Connect and initialize:**
```json
{
  "type": "init",
  "session_id": "unique-session-id",
  "secret_key": "your-session-secret",
  "model": "small",
  "language": "en"
}
```

**2. Stream raw PCM16 audio bytes** (16 kHz, mono)

**3. Receive transcription results:**
```json
{
  "type": "transcript",
  "text": "Hello world",
  "segments": [{"start": 0.0, "end": 1.5, "text": "Hello world"}],
  "language": "en",
  "is_final": false
}
```

**4. Stop the session:**
```json
{"type": "stop"}
```

## Available Models

| Model | Size | Speed | Accuracy |
|-------|------|-------|----------|
| tiny | 28 MB | Fastest | Basic |
| base | 142 MB | Fast | Good |
| small | 476 MB | Balanced | Better |
| medium | 1.5 GB | Slower | High |
| large-v3 | 3.0 GB | Slowest | Best |

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `HOST` | `0.0.0.0` | Server host |
| `PORT` | `8010` | Server port |
| `SESSION_SECRET_KEY` | — | Secret for transcription sessions |
| `MODEL_MANAGER_SECRET` | — | Secret for model management |
| `DEFAULT_WHISPER_MODEL` | `small` | Default transcription model |
| `MODELS_DOWNLOAD_ROOT` | `/app/models` | Path to store downloaded models |
| `DEVICE` | `auto` | Compute device (`auto`, `cuda`, `cpu`) |
| `COMPUTE_TYPE` | `float16` | Model precision |
| `VAD_FILTER` | `true` | Enable voice activity detection |

## Security

Two separate secret keys control access:

- **`SESSION_SECRET_KEY`** — required to open a WebSocket transcription session
- **`MODEL_MANAGER_SECRET`** — required to download, delete, or configure models

There is no user authentication system. Access is controlled entirely by these keys.

## Tech Stack

- [FastAPI](https://fastapi.tiangolo.com/) — async web framework
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) — optimized Whisper inference
- [WebSockets](https://websockets.readthedocs.io/) — real-time audio streaming
- [NVIDIA CUDA](https://developer.nvidia.com/cuda-toolkit) — GPU acceleration

## License

MIT
