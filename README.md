# SIGMA V86 - Autonomous YouTube Documentary Engine

A fully automated engine that generates documentary videos end-to-end — script, voiceover, visuals, and upload — using Google Cloud AI and the YouTube API. No manual editing required.

---

## What It Does

1. Picks a viral, mysterious documentary topic (or uses one you provide)
2. Writes a full multi-scene script via **Gemini 2.0 Flash**
3. Generates cinematic images via **Imagen** (Vertex AI)
4. Synthesizes professional narration via **Google Text-to-Speech**
5. Renders a 16:9 video + a Shorts-ready vertical clip via **MoviePy**
6. Uploads both directly to your **YouTube channel** — automatically

---

## Requirements

- Python 3.10+
- A **Google Cloud** project with these APIs enabled:
  - Vertex AI API
  - Cloud Text-to-Speech API
  - Cloud Storage API
  - YouTube Data API v3
- A **Service Account** (for AI services)
- An **OAuth 2.0 Client ID** (for YouTube uploads)

---

## Setup — Step by Step

### Step 1: Install dependencies

```bash
pip install -r requirements.txt
```

---

### Step 2: Get your Google Cloud credentials

You need **two** JSON files from Google Cloud Console:

**A) Service Account Key** (for AI — Gemini, Imagen, TTS):
1. Go to [Google Cloud Console](https://console.cloud.google.com/) → **IAM & Admin** → **Service Accounts**
2. Create a service account, grant it the **Owner** or **Vertex AI User** role
3. Click the account → **Keys** → **Add Key** → **Create new key** → JSON
4. Download the file

**B) OAuth Client Secret** (for YouTube uploads):
1. Go to **APIs & Services** → **Credentials** → **Create Credentials** → **OAuth client ID**
2. Application type: **Desktop app**
3. Download the JSON file

---

### Step 3: Place the credential files

Rename and place the downloaded files in the project root folder:

| Downloaded file | Rename to |
|---|---|
| Your Service Account JSON | `google_service_account.json` |
| Your OAuth Client Secret JSON | `youtube_client_secret.json` |

> **Template files** `google_service_account.json.example` and `youtube_client_secret.json.example` are included so you know the expected format.

---

### Step 4: Connect your YouTube channel

Run this once to authorize the app to upload to your channel:

```bash
python youtube_setup.py
```

A browser window will open. Sign in with your Google account and click **Allow**. A `token.json` file will be created — this lets the engine upload without asking again.

---

### Step 5: Test your connections (optional but recommended)

```bash
python test_api.py
```

This checks that your Service Account key is valid and that Gemini models are accessible.

```bash
python youtube_test.py
```

This confirms which YouTube channel the engine is connected to.

---

### Step 6: Launch the engine

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser. Configure your settings and hit **Start**.

---

## File Structure

```
SIGMA_Google_Native/
├── app.py                              # Main Streamlit application
├── youtube_setup.py                    # One-time YouTube OAuth setup
├── youtube_test.py                     # YouTube connection test
├── test_api.py                         # Google Cloud / Gemini connection test
├── requirements.txt                    # Python dependencies
├── google_service_account.json         # YOUR file — not committed to git
├── youtube_client_secret.json          # YOUR file — not committed to git
├── google_service_account.json.example # Template — safe to share
├── youtube_client_secret.json.example  # Template — safe to share
└── sigma_arsiv/                        # Generated videos saved here
```

---

## Security Notes

- **Never commit** `google_service_account.json`, `youtube_client_secret.json`, or `token.json` to git.
- The `.gitignore` in this repo blocks all `*.json` files except `*.json.example` templates.
- If you accidentally expose a key, revoke it immediately in Google Cloud Console.

---

## License

MIT License — free to use, modify, and distribute.
