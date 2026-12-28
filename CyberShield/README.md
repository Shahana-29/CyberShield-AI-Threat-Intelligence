# CyberShield – AI Cybersecurity Assistant

A locally runnable Flask application for preliminary inspection of suspicious messages, email text, and URLs. It includes a dark dashboard, heuristic indicators, risk scoring, local SQLite scan history, and an optional Dify chatbot connection.

## Important scope and safety note

The included scanner is a **starter heuristic**, not a trained machine-learning model, antivirus engine, or definitive phishing detector. It can miss threats and flag legitimate content. A low score does not establish safety. Do not open suspicious links, enter credentials, or submit private messages containing personal information. The app does not fetch or visit submitted URLs.

## Requirements

- Windows 10/11
- Python 3.10 or newer
- VS Code (recommended)

## Windows setup

Open the `CyberShield` folder in VS Code. Open **Terminal → New Terminal**, then run:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks environment activation, run this in the same terminal and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

Copy `.env.example` to `.env` if you want to configure optional Dify integration. Leave the API key blank to use the local scanner without Dify.

Start the app:

```powershell
python app.py
```

Open http://127.0.0.1:5000 in your browser. Stop the server with `Ctrl+C`.

## Features

- Message, email, and URL input modes
- Heuristic indicators for urgency, credential requests, prize claims, threats, and URL characteristics
- Preliminary 0–100 risk indicator score and Low/Medium/High labels
- URL parsing without visiting or resolving the submitted URL
- Local SQLite scan history with delete capability
- Optional Dify Chatflow/Chatbot API connection for cybersecurity Q&A
- Responsive dark dashboard

## Optional Dify setup

1. Create an application in your Dify workspace (Chatbot or Chatflow).
2. Configure it with a cybersecurity safety instruction and trusted reference material.
3. In the app's API access page, create an application API key.
4. Copy `.env.example` to `.env`.
5. Set `DIFY_API_KEY` in `.env`. If using a self-hosted Dify instance, set `DIFY_BASE_URL` to its API base URL.
6. Restart CyberShield.

The key is read only by the Python backend. Do not put it in `static/script.js`, HTML, or a public repository. The Dify endpoint used is `/chat-messages`; the application sends a blocking chat request.

## Project structure

```text
CyberShield/
├── app.py
├── database.py
├── detection/
│   └── analyzer.py
├── integrations/
│   └── dify.py
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   └── script.js
├── database/          # SQLite DB created on first run
├── requirements.txt
└── .env.example
```

## API endpoints

- `GET /` – dashboard
- `POST /api/analyze` – analyze JSON `{ "content": "...", "scan_type": "message|email|url" }`
- `GET /api/history` – latest 50 scan records
- `DELETE /api/history/<id>` – delete a scan record
- `POST /api/assistant` – send `{ "question": "..." }` to optional Dify integration

## Next development milestones

1. Add a documented, licensed phishing dataset and train/evaluate an ML classifier.
2. Add URL reputation checks using a threat-intelligence provider and an API key stored server-side.
3. Add automated tests, input redaction, authentication, and retention controls before hosting.
4. Add explainable model outputs and compare precision, recall, F1 score, and false-positive rate.

## License

This starter project is provided for educational development. Check the licenses and terms of any datasets, APIs, or models you add.
