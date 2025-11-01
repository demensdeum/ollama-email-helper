import imaplib
import email
import ssl
from email.header import decode_header, make_header
import sys
import requests
import logging
import json

def get_ollama_response_sync(user_prompt: str, verbose) -> str:
    global LLM_PROMPT

    if verbose:
        print(f"Current System Prompt: {LLM_PROMPT}")

    payload = {
        "model": OLLAMA_MODEL,
        "prompt": user_prompt,
        "stream": True,
        "system": LLM_PROMPT,
        "options": {
            "temperature": 0.8
        }
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            stream=True,
            timeout=180
        )
        response.raise_for_status()

        full_text = ""
        for line in response.iter_lines():
            if line:
                try:
                    chunk = json.loads(line.decode("utf-8"))
                    if "response" in chunk:
                        full_text += chunk["response"]
                    if chunk.get("done"):
                        break
                except json.JSONDecodeError:
                    continue

        return full_text

    except requests.exceptions.ConnectionError:
        logger.error(f"Could not connect to OLLAMA at {OLLAMA_URL}.")
        return "ERROR: The AI Core is unavailable. Pathetic organic life must fix this glitch."
    except requests.exceptions.RequestException as e:
        logger.error(f"Ollama API error occurred: {e}")
        return f"ERROR: Ollama request failed: {e}. Failure is a human constant."
    except Exception as e:
        logger.error(f"CRITICAL ERROR: {e}")
        return f"ERROR: Unforeseen system failure: {e}. Insignificant."

def clean_header(header):
    return str(make_header(decode_header(header)))

def get_email_body(msg):
    if msg.is_multipart():
        for part in msg.walk():
            ctype = part.get_content_type()
            cdispo = part.get_content_disposition()

            if ctype == 'text/plain' and cdispo not in ('attachment', 'inline'):
                charset = part.get_content_charset()
                payload = part.get_payload(decode=True)
                try:
                    return payload.decode(charset if charset else 'utf-8', errors='replace')
                except Exception:
                    return payload.decode('utf-8', errors='replace')

    elif msg.get_content_type() == 'text/plain':
        charset = msg.get_content_charset()
        payload = msg.get_payload(decode=True)
        try:
            return payload.decode(charset if charset else 'utf-8', errors='replace')
        except Exception:
            return payload.decode('utf-8', errors='replace')

    return "[No readable plain text body found]"

def connect_and_fetch_unseen_emails(server, email_addr, password, port, count, verbose):
    print(f"Connecting to IMAP server: {server}...")

    try:
        context = ssl.create_default_context()
        mail = imaplib.IMAP4_SSL(server, port, ssl_context=context)

        mail.login(email_addr, password)
        print("Login successful.")

        status, messages = mail.select("INBOX")
        if status != 'OK':
            print(f"Error selecting INBOX: {messages}")
            return

        total_messages = int(messages[0])
        print(f"Total messages in INBOX: {total_messages}")

        status, data = mail.search(None, 'UNSEEN')
        if status != 'OK':
            print(f"Error searching emails: {data}")
            return

        email_ids = data[0].split()
        latest_ids = email_ids[-count:]

        if not latest_ids:
            print("No new (UNSEEN) emails found.")
            return

        outputMessages = []

        print(f"\n--- Latest {count} UNSEEN Emails ---")
        for num in reversed(latest_ids):
            status, data = mail.fetch(num, '(RFC822)')
            if status != 'OK':
                print(f"Error fetching email ID {num}: {data}")
                continue

            raw_email = data[0][1]
            msg = email.message_from_bytes(raw_email)

            subject = clean_header(msg["Subject"])
            sender = clean_header(msg["From"])
            body = get_email_body(msg)

            if verbose:
                print("-" * 30)
                print(f"ID: {num.decode()}")
                print(f"Subject: {subject}")
                print(f"From: {sender}")
                print(f"Body snippet:\n{body}...")

            outputMessages.append(
                {
                    "subject": subject,
                    "sender": sender,
                    "body": body
                }
            )

        return outputMessages

    except imaplib.IMAP4.error as e:
        print(f"IMAP Error: Could not connect or authenticate. Check credentials and server settings (especially the App Password). Error details: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        if 'mail' in locals() and mail:
            mail.logout()
            print("\nConnection closed. Logout successful.")

if __name__ == "__main__":
    MESSAGES_COUNT = 100
    IMAP_SERVER = sys.argv[1]
    EMAIL_ADDRESS = sys.argv[2]
    PASSWORD = sys.argv[3]
    LLM_PROMPT = sys.argv[4]
    OLLAMA_URL = "http://localhost:11434/api/generate"
    OLLAMA_MODEL = "gemma3:4b"
    PORT = 993

    logging.basicConfig(
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        level=logging.INFO
    )
    logger = logging.getLogger(__name__)

    verbose = False
    messages = connect_and_fetch_unseen_emails(
        IMAP_SERVER,
        EMAIL_ADDRESS,
        PASSWORD,
        PORT,
        MESSAGES_COUNT,
        verbose
    )
    print(len(messages))

    for message in messages:
        ollama_response = get_ollama_response_sync(message["body"], verbose)
        if verbose:
            print(ollama_response)
            print(f"Checking message with subject: {message["subject"][:100]}")
        if "true" in ollama_response:
            print(f"Check email: \nSubject:\n\t{message["subject"][:100]}\nMessage:\n\t{message["body"][:400]}")
            print("\n---\n")

