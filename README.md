# ✂ SalonAI Lite

> Lightweight offline AI salon assistant — face recognition, smart queue, voice greetings,
> music automation, and staff tracking. **Zero monthly cost. Runs 100% locally.**

---

## What it does

| Feature | How |
|---|---|
| Face recognition | DeepFace + OpenCV — identifies customers & staff from webcam |
| Smart onboarding | Voice-guided flow for new faces |
| Voice greetings | Kokoro TTS (primary) · Coqui XTTS v2 (fallback) |
| Music automation | Plays preferred MP3 category per customer |
| Queue management | Auto-adds customers, assigns free staff |
| Staff status | Free / Busy / Offline with voice announcements |
| Live dashboard | Next.js dark UI — camera feed, queue, staff, voice log |

---

## Tech stack

```
Frontend  Next.js 14 · Tailwind CSS · TypeScript
Backend   FastAPI (Python 3.11+) · Uvicorn
Database  SQLite (single .db file, no server)
AI        DeepFace · OpenCV · Kokoro TTS · Coqui XTTS v2 · Ollama llama3
```

---

## Project structure

```
salonai-lite/
├── backend/
│   ├── main.py                  # FastAPI app entry point
│   ├── database.py              # SQLAlchemy models + SQLite
│   ├── config.py                # Settings via .env
│   ├── ws_manager.py            # WebSocket broadcast manager
│   ├── seed.py                  # Sample data loader
│   ├── test_voice.py            # Standalone TTS tester
│   ├── requirements.txt
│   ├── .env.example
│   ├── data/
│   │   ├── salon.db             # Auto-created on first run
│   │   ├── faces/               # Stored face images
│   │   ├── embeddings/          # Face embedding cache
│   │   └── music/
│   │       ├── relaxing/        # Drop .mp3 files here
│   │       ├── upbeat/
│   │       └── instrumental/
│   ├── services/
│   │   ├── face_service.py      # DeepFace recognition + onboarding
│   │   ├── camera_service.py    # OpenCV capture loop + MJPEG stream
│   │   ├── voice_service.py     # Kokoro / Coqui TTS
│   │   ├── queue_service.py     # Queue logic
│   │   ├── staff_service.py     # Staff status transitions
│   │   └── music_service.py     # pygame MP3 playback
│   └── routers/
│       ├── face.py · queue.py · staff.py
│       ├── music.py · camera.py · voice.py
└── frontend/
    ├── app/
    │   ├── page.tsx             # Dashboard
    │   ├── queue/page.tsx       # Queue screen
    │   └── staff/page.tsx       # Staff screen
    ├── components/
    │   ├── StatCard.tsx · QueueCard.tsx
    │   ├── StaffCard.tsx · VoiceLog.tsx
    └── lib/
        ├── api.ts               # Typed API client
        └── useSocket.ts         # WebSocket hook
```

---

## Prerequisites

| Tool | Min version | Notes |
|---|---|---|
| Windows 10/11 | — | 64-bit required |
| Python | 3.11 | 3.12 works too |
| Node.js | 18 LTS | For Next.js frontend |
| Ollama | latest | Local LLM runtime |
| Git | any | Optional but recommended |
| Webcam | any | USB or built-in |

---

## STEP-BY-STEP INSTALLATION (Windows)

### 1 — Install Python 3.11

1. Go to https://www.python.org/downloads/
2. Download **Python 3.11.x** (Windows installer 64-bit)
3. Run installer — **tick "Add Python to PATH"** before clicking Install
4. Verify:
   ```cmd
   python --version
   ```
   Expected: `Python 3.11.x`

---

### 2 — Install Node.js 18 LTS

1. Go to https://nodejs.org/
2. Download **LTS** version (18.x or 20.x)
3. Run installer with defaults
4. Verify:
   ```cmd
   node --version
   npm --version
   ```

---

### 3 — Install Ollama + llama3

1. Go to https://ollama.com/download
2. Download and run the **Windows installer**
3. After install, open a new terminal and pull the model:
   ```cmd
   ollama pull llama3
   ```
   > ⚠ llama3 is ~4.7 GB — allow 10–20 minutes on a normal connection.
4. Verify Ollama is running:
   ```cmd
   ollama list
   ```
   You should see `llama3` listed.

> Ollama runs as a background service automatically after install.
> API is available at `http://localhost:11434`

---

### 4 — Install Visual C++ Build Tools (required for DeepFace)

DeepFace compiles native extensions — you need the Microsoft build tools.

1. Go to https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. Download and run **Build Tools for Visual Studio**
3. In the installer select: **"Desktop development with C++"**
4. Install (~3–4 GB) and restart your PC

> **Shortcut**: if you have Visual Studio already installed, you already have this.

---

### 5 — Clone / download the project

```cmd
:: Option A – Git
git clone https://github.com/your-repo/salonai-lite.git
cd salonai-lite

:: Option B – unzip the downloaded archive
cd salonai-lite
```

---

### 6 — Backend setup

Open **Command Prompt** or **PowerShell** in the `backend/` folder:

```cmd
cd backend
```

#### 6a — Create a virtual environment

```cmd
python -m venv venv
venv\Scripts\activate
```

Your prompt should now show `(venv)`.

#### 6b — Install Python dependencies

```cmd
pip install --upgrade pip
pip install -r requirements.txt
```

> This installs DeepFace, FastAPI, OpenCV, Kokoro, pygame, etc.
> First run may take 5–10 minutes.

#### 6c — Install Kokoro TTS model

```cmd
pip install kokoro
python -c "from kokoro import KPipeline; KPipeline(lang_code='a')"
```

> Kokoro downloads voice models (~300 MB) on first use automatically.

#### 6d — (Optional) Install Coqui XTTS v2 for richer voice

```cmd
pip install TTS
python -c "from TTS.api import TTS; TTS('tts_models/multilingual/multi-dataset/xtts_v2')"
```

> Coqui downloads ~1.5 GB on first use. Skip this if Kokoro is sufficient.

#### 6e — Configure environment

```cmd
copy .env.example .env
```

Edit `.env` in Notepad if needed (camera index, voice engine, etc.).
Defaults work for most setups.

#### 6f — Create the database + seed sample data

```cmd
python seed.py
```

Expected output:
```
✅  Seed complete.
   Staff:     Rahul, Priya, Amir, Sneha
   Customers: Arjun, Meera, Kabir
   Queue:     Arjun → waiting (assigned to Rahul)
```

#### 6g — Add music files

Drop `.mp3` files into:
```
backend/data/music/relaxing/
backend/data/music/upbeat/
backend/data/music/instrumental/
```

Any MP3 works — the system picks a random track from the active category.

---

### 7 — Frontend setup

Open a **second** terminal in the `frontend/` folder:

```cmd
cd frontend
npm install
```

---

### 8 — Run the system

You need **two terminals** running simultaneously.

#### Terminal 1 — Backend

```cmd
cd backend
venv\Scripts\activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Expected output:
```
📷  Camera loop started.
✅  SalonAI Lite backend started
INFO:     Uvicorn running on http://0.0.0.0:8000
```

#### Terminal 2 — Frontend

```cmd
cd frontend
npm run dev
```

Expected output:
```
  ▲ Next.js 14.x
  - Local: http://localhost:3000
```

---

### 9 — Open the app

Open your browser and go to:

```
http://localhost:3000
```

| Page | URL |
|---|---|
| Dashboard | http://localhost:3000 |
| Queue | http://localhost:3000/queue |
| Staff | http://localhost:3000/staff |
| API docs | http://localhost:8000/docs |

---

### 10 — Camera setup

The webcam starts automatically when the backend boots.

**If camera is not detected:**

1. Check `CAMERA_INDEX` in your `.env` file
   - `0` = default / built-in webcam
   - `1` = second camera (e.g. USB)
2. Make sure no other app (Teams, Zoom) has exclusive camera access
3. Test the camera index:
   ```cmd
   python -c "import cv2; cap=cv2.VideoCapture(0); print(cap.isOpened())"
   ```

---

### 11 — Test voice synthesis

Without starting the full server:

```cmd
cd backend
venv\Scripts\activate
python test_voice.py
```

For a specific engine:
```cmd
python test_voice.py --engine coqui
python test_voice.py --text "Rahul is now available."
```

---

## First-time usage walkthrough

1. **Start both servers** (see Step 8)
2. Open `http://localhost:3000`
3. The camera feed appears on the dashboard
4. **Walk in front of the webcam**
5. If your face is recognised → greeted by name, added to queue
6. If unknown → onboarding triggers (use the `/api/face/onboard/customer` or `/api/face/onboard/staff` API)
7. Staff faces auto-mark them as "free" when detected
8. Use the **Queue** page to advance customers through service
9. Use the **Staff** page to manually toggle staff status

---

## Common issues

| Problem | Fix |
|---|---|
| `No module named 'deepface'` | Run `pip install -r requirements.txt` inside `(venv)` |
| `Camera not found` | Change `CAMERA_INDEX=1` in `.env` |
| `Kokoro voice model not found` | Run `python -c "from kokoro import KPipeline; KPipeline(lang_code='a')"` |
| `ollama: command not found` | Restart terminal after Ollama install |
| Frontend shows blank | Ensure backend is running on port 8000 first |
| `sounddevice` error | Install `pipwin` then `pipwin install pyaudio` |
| Build tools missing | Install Visual C++ Build Tools (Step 4) |
| Port 8000 in use | Change `PORT=8001` in `.env` and update `next.config.js` rewrite |

---

## Environment variables reference

| Variable | Default | Description |
|---|---|---|
| `TTS_ENGINE` | `kokoro` | `kokoro` or `coqui` |
| `KOKORO_VOICE` | `af_heart` | Kokoro voice ID |
| `FACE_RECOGNITION_MODEL` | `Facenet512` | DeepFace model |
| `FACE_DISTANCE_THRESHOLD` | `0.40` | Match strictness (lower = stricter) |
| `CAMERA_INDEX` | `0` | Webcam device index |
| `DETECTION_INTERVAL_SEC` | `2.0` | Seconds between recognition attempts |
| `WHISPER_MODEL` | `base` | STT model size if used |
| `OLLAMA_MODEL` | `llama3` | Local LLM model |
| `DEFAULT_MUSIC_CATEGORY` | `relaxing` | Category played on startup |

---

## API reference (quick)

```
GET  /health                      → system status
POST /face/recognize              → recognize a base64 frame
POST /face/onboard/customer       → register new customer
POST /face/onboard/staff          → register new staff member
GET  /queue/                      → list active queue
GET  /queue/stats                 → queue counts
POST /queue/{id}/status           → advance queue status
GET  /staff/                      → list all staff
GET  /staff/stats                 → staff counts by status
PATCH /staff/{id}/status          → update staff status
GET  /music/status                → current music state
POST /music/play                  → play a category
POST /music/stop                  → stop music
GET  /camera/stream               → MJPEG live feed
GET  /voice/logs                  → recent voice announcements
WS   /ws                          → live event stream
```

Full interactive docs: **http://localhost:8000/docs**

---

## License

MIT — free to use, modify, and deploy.
