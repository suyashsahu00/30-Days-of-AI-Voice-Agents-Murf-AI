```markdown
# 🦄 30 Days of AI Voice Agents – Sydney's Conversational Agent

A fully conversational, memory-enabled voice agent built from scratch during #30DaysOfVoiceAgents!  
Speak to your AI, get context-aware, human-like replies, and enjoy a beautiful one-click chat UI powered by Murf, AssemblyAI, and Google Gemini.

---

## 🚀 Features

- 🎤 **One-click voice chat:** Start/stop recording with a single button, auto-plays AI's reply.
- 🧠 **Chat memory:** Each conversation remembers ALL previous messages (session-based memory using unique URLs).
- 🤖 **AI pipeline:** Includes speech-to-text (AssemblyAI), LLM (Gemini), text-to-speech (Murf.ai).
- 💬 **Modern UI:** Animated, stateful record button, chat bubbles, no clutter!
- 🔊 **Replay last reply:** Instantly replay the most recent AI audio output.
- 🛡️ **Robust error handling:** Never leaves you with silence—always a friendly fallback voice if any API fails.
- 🏷️ **Session links:** Shareable session links (`session_id` in URL) for persistent, private chat history.

---

## 🏗️ Technologies Used

- **Frontend:** Vanilla JS, HTML/CSS (animated UI, audio, chat)
- **Backend:** Python FastAPI, async/await, in-memory session store
- **APIs:**  
  - [AssemblyAI](https://www.assemblyai.com/) – Speech-to-text  
  - [Google Gemini](https://ai.google.dev/gemini-api/) – Language Model (LLM)  
  - [Murf.ai](https://murf.ai/) – Text-to-speech  
- **Dev Tools:** Python dotenv, httpx, CORS, Uvicorn

---

## 🧩 Architecture

```

[User Speaks]
↓
[Frontend JS] ———→ [FastAPI backend]
│
+-------------------+----------------------+
|         |             |                  |
[Speech-to-Text]   [Contextual LLM]    [Text-to-Speech]
(AssemblyAI API)   (Gemini API)        (Murf API)
|                  |                  |
+------------------+------------------+
│
[Audio reply + text]
↓
[Frontend: auto-plays, displays in chat]

```

- **Session history** (in-memory dict) for each unique chat.
- **Frontend** stores `session_id` in the URL as a query param.
- **All messages (user + assistant)** are stored and used for LLM context.

---

## 🏃‍♂️ Get Started

### 1. Clone this repo

```

git clone https://github.com/suyashsahu00/CODING.git
cd CODING
mv "30 Days of AI Voice Agents Murf AI" ../
rm -rf CODING


```

### 2. Backend Setup

```

cd backend
pip install -r requirements.txt

# Create .env in backend/ with your keys (see below)

uvicorn app:app --reload

```

### 3. Frontend

```

cd ../frontend

# Open index.html in your browser (allow microphone)

```

---

### 🗝️ Environment Variables (`.env` file for backend):

```

MURF_API_KEY=your_murf_api_key
ASSEMBLYAI_API_KEY=your_assemblyai_api_key
GEMINI_API_KEY=your_gemini_api_key

```

*You need valid API keys for all 3 services. Get them from their official websites.*

---

## 🔌 API Endpoints

- `POST /agent/chat/{session_id}` — send audio and get AI reply
- `GET /agent/chat/{session_id}/history` — fetch chat history
- All docs at `/docs` (Swagger UI)

---
## 📸 Screenshots

*(Add fresh screenshots of the chat UI and the beautiful one-click record UI here!)*

---

## 💎 What to Know for Mastery

- Understand **FastAPI basics**: route types, async/await, CORS, environment config
- **REST** principles and stateless communication
- **Audio** pipeline: encoding, file upload, base64, async APIs
- **Frontend state management**: updating UI by user/app state
- How to add, secure, and load **API keys** for third-party cloud services
- Debugging and using logs/terminal to find backend issues

---



---
```


***

## What You Need to Know for Complete Mastery

- **FastAPI**: How to write endpoints, async patterns, path vs. query params, import/export, serving static files, error handling.
- **JavaScript DOM**: State-driven UI, event listeners, playback, dynamic styling.
- **RESTful practices**: Separating POST (actions/audio) from GET (history).
- **Audio encoding \& browser APIs**: MediaRecorder, FormData, Blob handling.
- **Base64**: Converting binary audio to data URLs for playback.
- **API keys \& env**: Storing and loading sensitive data securely.
- **Debugging**: Use both terminal/console logs and browser dev tools.

***

```markdown
