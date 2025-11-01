# 📬 IMAP Email Fetcher + Ollama AI Analyzer

This Python script connects to an IMAP email inbox, retrieves **unseen (unread)** emails, and analyzes their contents using an **Ollama AI model** (such as `gemma3:4b`).  

It’s useful for automatically processing or filtering new messages using an LLM — for example, detecting spam, task emails, or certain trigger phrases.

---

## 🧠 Features

- Connects securely to an IMAP server (SSL)
- Fetches a specified number of unseen (UNSEEN) emails
- Decodes message headers and plain-text bodies
- Sends each email’s body to an **Ollama local API** for AI-based analysis
- Handles connection, request, and decoding errors gracefully
- Prints flagged or relevant emails based on AI results

---

## 🧰 Requirements

- **Python 3.9+**
- Local **[Ollama](https://ollama.com/)** instance running and accessible (default: `http://localhost:11434`)
- The following Python packages:
  ```bash
  pip install requests
  ```

---

## ⚙️ Usage

### 1. Run the Script
```bash
python imap_ollama_analyzer.py <IMAP_SERVER> <EMAIL_ADDRESS> <PASSWORD> "<LLM_PROMPT>"
```

### Example
```bash
python imap_ollama_analyzer.py imap.gmail.com myemail@gmail.com myapppassword "Decide if this email contains a task request. Return 'true' if yes."
```

### 2. What Happens
- Connects to your email inbox over IMAP (port 993)
- Retrieves up to **100 unseen messages**
- For each message:
  - Extracts the sender, subject, and body
  - Sends the email body to the **Ollama** API
  - If the AI response contains `"true"`, prints the email’s subject and body

---

## 🔧 Configuration

You can modify the following constants in the script:
```python
MESSAGES_COUNT = 100
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "gemma3:4b"
PORT = 993
```

---

## 🧩 Example Output

```
Connecting to IMAP server: imap.gmail.com...
Login successful.
Total messages in INBOX: 315
--- Latest 100 UNSEEN Emails ---
Connection closed. Logout successful.
12
Check email:
Subject:
    Meeting schedule update
Message:
    Hi, please confirm your availability for tomorrow's review session...
---
```

---

## 🧠 How the AI Is Used

Each email body is sent as a prompt to Ollama:

```python
payload = {
    "model": OLLAMA_MODEL,
    "prompt": user_prompt,
    "stream": True,
    "system": LLM_PROMPT,
    "options": {"temperature": 0.8}
}
```

This allows you to define the AI’s behavior dynamically by providing a **system prompt** (passed as the 4th argument).

For instance, the prompt:
```
"Analyze this email. Return 'true' if it is about project deadlines."
```
lets the model act as an intelligent filter.

---

## 🪓 Error Handling

The script includes robust error handling for:
- IMAP authentication and connection issues
- Email parsing errors
- Ollama API timeouts or unavailable endpoints

Each failure is logged and won’t crash the entire process.

---

## 🧾 License

MIT License © 2025  
You are free to use, modify, and distribute this script with attribution.

---

## 🧑‍💻 Author

Developed by **Ilia Prokhorov**  
Inspired by the idea of automating inbox analysis using local AI models.
