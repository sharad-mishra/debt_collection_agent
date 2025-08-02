
# VoiceBotX – AI-Powered Debt Collection Agent

## 📞 Overview

**VoiceBotX** is a Python-based AI voicebot system for automated debt collection. It initiates outbound calls to defaulters and handles inbound calls using Twilio, LiveKit, and AI plugins like Cartesia (TTS), Deepgram (STT), and OpenAI (LLM).

Designed for **MoneyGlitch Bank**, the bot stores conversation transcripts and can optionally support audio recordings (currently disabled due to LiveKit limitations).

---

## ✨ Features

- **Outbound Calls** – Automatically initiates calls to defaulters listed in `defaulters.json` via Twilio.
- **Inbound Calls** – Receives and handles calls routed through Twilio SIP trunk or TwiML Bin.
- **LiveKit Agent** – Conducts real-time natural language conversations using AI plugins.
- **Transcripts** – Logs conversations in `transcripts/`.
- **Recordings** – (Temporarily Disabled) Call recordings can be saved to `recordings/`.
- **Frontend Options** – Call reception via call forwarding, Zoiper softphone, or Twilio Client.

---

## 🛠️ Technologies Used

- **Python 3.10** – Core programming.
- **Twilio Programmable Voice** – Voice call management.
- **LiveKit** – Real-time voice room setup.
- **AI Plugins**:
  - `livekit-plugins-cartesia` – Text-to-Speech (TTS)
  - `livekit-plugins-deepgram` – Speech-to-Text (STT)
  - `livekit-plugins-openai` – Language model interaction
- **Zoiper Softphone** – SIP-based desktop client for answering calls.

---

## 📁 Project Structure

```
debt_collection_agent/
├── agent.py              # Voice bot logic with LiveKit & plugins
├── call_defaulter.py     # Outbound call trigger
├── defaulters.json       # List of defaulters
├── .env                  # Environment variables
├── transcripts/          # Transcripts storage
├── recordings/           # Recordings storage (currently unused)
└── README.md             # Project documentation
```

---

## ⚙️ Setup Instructions

### 1. Clone Repository
```bash
git clone <repository_url>
cd debt_collection_agent
```

### 2. Create & Activate Virtual Environment
```bash
python -m venv venv
# Windows:
.env\Scripts\Activate.ps1
```

### 3. Install Dependencies
```bash
pip install twilio==9.3.3 livekit==0.13.0 \
    livekit-plugins-deepgram==0.13.0 \
    livekit-plugins-cartesia==0.13.0 \
    livekit-plugins-openai==0.13.0
```

### 4. Configure `.env`
```
# Twilio Credentials
TWILIO_ACCOUNT_SID=YOUR_TWILIO_ACCOUNT_SID_HERE         # e.g., starts with ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=YOUR_TWILIO_AUTH_TOKEN_HERE           # e.g., a long alphanumeric string
TWILIO_PHONE_NUMBER=YOUR_TWILIO_PHONE_NUMBER_HERE       # e.g., +1234567890
TWILIO_SIP_TRUNK_DOMAIN=debt-collection.pstn.twilio.com # your configured SIP Trunk FQDN

# LiveKit Credentials
LIVEKIT_URL=YOUR_LIVEKIT_SERVER_URL_HERE
LIVEKIT_API_KEY=YOUR_LIVEKIT_API_KEY_HERE
LIVEKIT_API_SECRET=YOUR_LIVEKIT_API_SECRET_HERE

```

---

## ☎️ Twilio Configuration



#### TwiML Bin (Inbound)
```xml
<Response>
    <Dial>
        <Client>agent</Client>
    </Dial>
</Response>
```
### Primary Account
- Add your verified phone number to the **Verified Caller IDs** section.
- Link your phone number to either a **SIP trunk** or a **TwiML Bin** for call routing.

### SIP Trunk
- **Origination**: `sip:sip.livekit.cloud`
- **Termination**: `debt-collection.pstn.twilio.com`
- **Auth**: IP ACL (e.g., `34.203.250.0/23`), or Credential List

### Secondary Account (For +12563887162)
- **Call Forwarding** TwiML:
```xml
<Response>
    <Dial><defaulter_phone></Dial>
</Response>
```
- Zoiper softphone or Twilio Client can also be used for answering.

---

## 🔉 Softphone Setup (Optional)

1. Install **Zoiper**
2. Use SIP trunk credentials from secondary account:
   - Username:
   - Password:
   - Domain: `<your-trunk>.pstn.twilio.com`

---

## 🧾 Defaulters List (`defaulters.json`)

```json
[
    {
        "id": 0,
        "name": "Test User",
        "phone": "xxxxx",
        "amount": 500.0,
        "due_date": "2025-05-01",
        "service": "credit card bill"
    }
]
```

---

## ▶️ Usage

### Outbound Call
```bash
# Start agent
python agent.py

# Initiate call
python call_defaulter.py --defaulter-id 0
```

### Inbound Call
- Call from a verified number
- Answer via SIP or Twilio Client (if implemented)

### Post-call Verification
- Check logs in `transcripts/`
- Review Twilio Console call logs

---

## 💻 Frontend Options

- **Zoiper Softphone**: SIP-based reception
- **Call Forwarding**: Defaulter’s phone receives the call
- **Twilio Client** *(optional)*:
  - Create a TwiML App
  - Use Twilio JS SDK to integrate

---

## 🧰 Troubleshooting

| Issue             | Fix                                                                 |
|------------------|----------------------------------------------------------------------|
| Call fails        | Check Twilio call logs, ensure verified numbers                     |
| Agent not speaking| Confirm LiveKit is running, validate `.env` credentials             |
| No recordings     | Egress is disabled – consider upgrading LiveKit or SDK              |
| Softphone issues  | Recheck Zoiper configuration, test SIP connectivity                 |

---

## 🚀 Next Steps

- [ ] Implement browser-based Twilio Client.
- [ ] Enable call recordings after LiveKit upgrade.
- [ ] Upgrade to a paid Twilio account for external calls.
- [ ] Add frontend dashboard for tracking calls & defaulters.

---

## 📝 Notes

- Only verified numbers can be called on Twilio trial.
- Contact developer with call logs or transcript files for debugging.

**Last updated**: July 31, 2025 – 4:50 PM IST

---

© VoiceBotX | MoneyGlitch Bank Project
