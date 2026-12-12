<p align="center">
    <a href="https://www.python.org/"><img alt="Python" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=fff" /></a>
    <a href="https://fastapi.tiangolo.com/"><img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=fff" /></a>
    <a href="https://www.assemblyai.com/docs/voice-agents/voice-agent-api/overview"><img alt="AssemblyAI Voice Agent API" src="https://img.shields.io/badge/AssemblyAI-Voice%20Agent%20API-2545D3?style=for-the-badge" /></a>
    <a href="https://github.com/AparCode/music-theory-assistant/actions/workflows/tests.yml"><img alt="Tests" src="https://img.shields.io/github/actions/workflow/status/AparCode/music-theory-assistant/tests.yml?branch=main&label=Tests&style=for-the-badge" /></a>
    <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-4CBB17?style=for-the-badge" /></a>
</p>

<p align="center">
    <a href="https://aparcode.github.io/music-theory-assistant/">Web UI</a> ·
    <a href="https://aparcode.github.io/aparfolio/">Portfolio</a>
</p>

# 🎵 Music Theory Agent

Music Theory Agent is a voice assistant you can talk to about music theory. You ask it out loud about scales, chords, progressions or melody ideas, and it talks back like a tutor and songwriting buddy. I built it in June 2026 for a hackathon with a one-hour time limit, using [AssemblyAI's Voice Agent API](https://www.assemblyai.com/docs/voice-agents/voice-agent-api/overview). The hackathon required us to build with Claude, so Claude helped write the code.

It started as a desktop app (Python + Tkinter), and then I moved it to the browser so anyone could try it without installing anything. The web version runs on GitHub Pages, and a tiny FastAPI backend hands out short-lived tokens so my API key never ends up in the browser.

> [!NOTE]
> This is a hackathon prototype, not an ongoing project. Apart from one debugging fix in August 2026, I haven't worked on it since June. The voice pipeline is written, but I haven't confirmed a full end-to-end voice conversation on the current version, and typed chat is still a placeholder. See [Limitations](#limitations) for details.

## Contents

- [In Action](#in-action)
- [Tech Stack](#tech-stack)
- [How It Works](#how-it-works)
- [Limitations](#limitations)
- [Installation](#installation)
- [How to Use](#how-to-use)
- [Deploying Your Own Copy](#deploying-your-own-copy)
- [Testing](#testing)
- [Project Structure](#project-structure)
- [Ideas for Future Work](#ideas-for-future-work)
- [Author](#author)
- [Acknowledgments](#acknowledgments)
- [License](#license)

## In Action

<p align="center">
    <img width="900" src="media/web-ui.png" alt="Music Theory Agent web interface in a dark theme: a sidebar with Conversation, Progressions, Notes and Audio, the agent's greeting message in the chat area, and a microphone button with a text box at the bottom" />
</p>

This is the web UI in its idle state, before a session starts. You click the mic button to start talking, and the agent's replies show up in the chat while it speaks them out loud.

## Tech Stack

- **Voice AI:** AssemblyAI Voice Agent API (speech recognition, turn detection, the agent's reply and text-to-speech in one WebSocket session)
- **Backend:** Python, FastAPI, Uvicorn, HTTPX (hosted on Render)
- **Web App:** HTML, CSS, JavaScript, Web Audio API (hosted on GitHub Pages)
- **Desktop App:** Python, Tkinter, sounddevice, NumPy, websockets, python-dotenv
- **AI Assistance:** Claude (required by the hackathon)
- **Testing:** pytest, GitHub Actions

## How It Works

### Web App

```mermaid
flowchart LR
    U([You]) -->|mic audio| B["Browser UI<br/>docs/index.html"]
    B -->|1. GET /token| R["FastAPI backend<br/>backend/main.py"]
    R -->|2. mint temp token<br/>API key stays here| A[("AssemblyAI<br/>token endpoint")]
    R -->|3. token| B
    B <-->|"4. WebSocket ?token=<br/>PCM16 audio + events"| V[("AssemblyAI<br/>Voice Agent API")]
    B -->|spoken reply| U
```

When you press the mic button, the browser first asks my backend for a token. The backend uses my API key to request a temporary token from AssemblyAI (it expires after 5 minutes, and a session can last up to 1 hour). Then, the browser opens a WebSocket straight to the Voice Agent API with that token, so your audio never passes through my server.

### Desktop App

```mermaid
flowchart LR
    M["Microphone<br/>audio.py"] -->|24 kHz PCM16 chunks| G["Tkinter app + agent loop<br/>gui.py"]
    G <-->|"WebSocket<br/>Bearer API key from .env"| V[("AssemblyAI<br/>Voice Agent API")]
    G -->|reply audio| S["Speaker<br/>audio.py"]
```

The desktop version skips the backend and connects with the API key from your local `.env` file.

### The Voice Session

Both versions send the same kind of session setup when they connect:

- **Tutor Persona** - a system prompt that tells the agent to act as a warm, concise music theory tutor and creative collaborator, plus a greeting.
- **Music Keyterms** - words like *Dorian*, *Mixolydian*, *tritone*, *ii-V-I* and *circle of fifths*, so speech recognition doesn't trip over music vocabulary.
- **Turn Detection with Barge-In** - voice activity detection decides when you're done talking, and you can interrupt the agent mid-sentence. When that happens, the app clears any queued reply audio.
- **Audio Format** - raw 16-bit PCM, mono, at 24 kHz in both directions, sent in 50 ms chunks. The agent replies with the "james" voice.

## Limitations

- **End-to-end voice is unverified.** The code is written for the full voice loop, but I don't have a recording or log of a successful conversation on the current version. I ran into a button that stopped responding near the end of development, and I haven't confirmed that the fix made it into this version.
- **Typed chat is a placeholder.** In the web app, typing a message just gets a reply asking you to use the mic. In the desktop app, typed messages are only shown in the chat. Neither one sends text to the agent yet.
- **Sidebar items are visual only.** Progressions, Notes, Settings and Audio don't open anything yet.
- **The hosted backend may be asleep.** The backend runs on Render's free tier, which spins down when idle, so the first request can take a while. When I checked in December 2026, the service started waking up but didn't finish within about a minute, so the web UI may not be able to start a session right now.
- **`agent.py` is not wired up.** It's a console version of the agent loop with no entry point. The desktop app uses its own copy of the loop in `gui.py`.
- **The desktop window is cramped.** At the default 860x620 size, the input controls can get cut off on some displays, so you might need to resize the window.

## Installation

You'll need an [AssemblyAI](https://www.assemblyai.com/) API key that has access to the Voice Agent API.

First, clone the repository:

```bash
git clone https://github.com/AparCode/music-theory-assistant.git
cd music-theory-assistant
```

Then, create a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
```

Finally, install the dependencies for the part you want to run:

```bash
# Desktop app (Python 3.12+)
pip install -r requirements.txt

# Backend for the web app (Python 3.11+)
pip install -r backend/requirements.txt
```

On Linux, the desktop app also needs PortAudio and Tkinter from your package manager (for example, `sudo apt install libportaudio2 python3-tk`).

> [!IMPORTANT]
> Never commit your real API key. Keep it in `.env` (which is already gitignored) or in your hosting provider's environment variables.

## How to Use

### Desktop App

Copy the example environment file and add your key:

```bash
cp .env.example .env
# then edit .env so it says ASSEMBLYAI_API_KEY=your_key_here
```

To start the app, use this command:

```bash
python gui.py
```

Click the mic button, wait for the status to say it's listening, and start asking questions.

### Web App (Locally)

First, start the backend with your key:

```bash
cd backend
ASSEMBLYAI_API_KEY=your_key_here uvicorn main:app --reload --port 8000
```

Then, change `BACKEND_URL` near the top of the script in `docs/index.html` to `http://localhost:8000`.

Finally, serve the web app from the repository root and open http://localhost:5500 in your browser:

```bash
python -m http.server 5500 --directory docs
```

The backend already allows requests from `localhost:5500` and `localhost:3000`. Some questions you can try asking are:

- "What's the difference between Dorian and natural minor?"
- "Give me a moody jazz progression in D minor."
- "Why does a ii-V-I sound so resolved?"

## Deploying Your Own Copy

### Backend on Render

1. Create a new **Web Service** on [Render](https://render.com/) from your fork, with `backend` as the root directory.
2. Use Python 3.11, the build command `pip install -r requirements.txt` and the start command `uvicorn main:app --host 0.0.0.0 --port $PORT`.
3. Add `ASSEMBLYAI_API_KEY` as an environment variable.
4. Add your GitHub Pages origin (for example, `https://your-username.github.io`) to `ALLOWED_ORIGINS` in `backend/main.py`.

### Web App on GitHub Pages

1. In `docs/index.html`, set `BACKEND_URL` to your Render URL.
2. In your repository, go to **Settings → Pages**, choose **Deploy from a branch**, then pick `main` and the `/docs` folder.

Microphone access needs HTTPS, and both GitHub Pages and Render serve HTTPS by default.

## Testing

The tests cover the token backend without any network calls or real API keys. They check `/health`, the missing-key error, a mocked successful token request (including the 5-minute and 1-hour limits) and a mocked AssemblyAI failure.

To run them, use these commands:

```bash
pip install -r requirements-dev.txt
pytest
```

GitHub Actions runs the same tests on every push and pull request. The voice session, microphone and speaker code isn't covered by automated tests because it needs real audio devices and a live API key.

## Project Structure

```
music-theory-assistant/
├── backend/
│   ├── main.py            # FastAPI server that mints temporary tokens
│   └── requirements.txt   # Backend dependencies
├── docs/
│   └── index.html         # Browser app (served by GitHub Pages)
├── media/
│   └── web-ui.png         # README screenshot
├── tests/
│   └── test_backend.py    # Offline backend tests
├── agent.py               # Console version of the agent loop (no entry point)
├── audio.py               # Microphone capture and speaker playback
├── gui.py                 # Tkinter desktop app
├── requirements.txt       # Desktop app dependencies
├── requirements-dev.txt   # Test dependencies
└── .env.example           # Template for your API key
```

## Ideas for Future Work

- Confirm and record a full voice conversation on the deployed version.
- Send typed messages to the agent instead of showing a placeholder reply.
- Make the Progressions and Notes sections actually save things from the conversation.

## Author

- **Aparnaa Senthilnathan** - [@AparCode](https://github.com/AparCode)

## Acknowledgments

- [AssemblyAI Voice Agent API documentation](https://www.assemblyai.com/docs/voice-agents/voice-agent-api/overview)

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
