# Lyftr AI — Backend Assignment  
## Containerized Webhook API

## 📌 Overview

This project is a production-style backend service built using **FastAPI**.  
It ingests WhatsApp-like webhook messages **exactly once**, validates requests using **HMAC-SHA256 signatures**, stores data in **SQLite**, and exposes APIs for message listing, analytics, health checks, and structured logging.

The application is fully **containerized using Docker Compose** and follows **12-factor application principles**.

---

## 🛠️ Tech Stack

- **Language:** Python 3.12  
- **Framework:** FastAPI  
- **Database:** SQLite  
- **Containerization:** Docker & Docker Compose  
- **Validation:** Pydantic  
- **Logging:** Structured JSON logs  

---

## 📂 Project Structure

lyftr-backend/
│
├── app/
│ ├── main.py # FastAPI app & routes
│ ├── config.py # Environment configuration
│ ├── models.py # Database schema & initialization
│ ├── storage.py # Database operations
│ ├── logging_utils.py # Structured JSON logging
│
├── tests/ # (Optional) test cases
│
├── Dockerfile
├── docker-compose.yml
├── Makefile
└── README.md

yaml
Copy code

---

## 🚀 How to Run

### 1️⃣ Set Environment Variables

```bash
export WEBHOOK_SECRET="testsecret"
(Windows PowerShell)

powershell
Copy code
$env:WEBHOOK_SECRET="testsecret"
2️⃣ Start the Application
bash
Copy code
make up
or

bash
Copy code
docker compose up -d --build
The API will be available at:

arduino
Copy code
http://localhost:8000
🩺 Health Endpoints
GET /health/live
Returns 200 once the application is running.

GET /health/ready
Returns 200 only if:

Database is reachable

WEBHOOK_SECRET is set

🔐 Webhook Ingestion
POST /webhook
Ingests inbound messages exactly once.

Signature Validation
Header: X-Signature

Signature format:

scss
Copy code
hex(HMAC_SHA256(WEBHOOK_SECRET, raw_request_body))
Behavior
Missing or invalid signature → 401

Invalid payload → 422

First valid message → 200

Duplicate message → 200 (idempotent)

Example Payload
json
Copy code
{
  "message_id": "m1",
  "from": "+919876543210",
  "to": "+14155550100",
  "ts": "2025-01-15T10:00:00Z",
  "text": "Hello"
}
📩 Message Listing
GET /messages
Supports pagination and filtering.

Query Parameters
limit (default: 50, max: 100)

offset (default: 0)

from (filter by sender)

since (ISO-8601 timestamp)

q (case-insensitive text search)

Response
json
Copy code
{
  "data": [...],
  "total": 4,
  "limit": 2,
  "offset": 0
}
Messages are ordered by:

sql
Copy code
ts ASC, message_id ASC
📊 Analytics
GET /stats
Returns message-level analytics including:

Total messages

Unique senders

Top senders (up to 10)

First and last message timestamps

📜 Logging
Each request emits one structured JSON log line containing:

ts

level

request_id

method

path

status

latency_ms

Webhook requests additionally include:

message_id

dup

result (created, duplicate, invalid_signature, etc.)

Logs are suitable for tools like jq and log aggregation systems.

🧱 Design Decisions
Idempotency: Enforced using a PRIMARY KEY (message_id) constraint.

Security: HMAC verification performed on raw request bytes with constant-time comparison.

Reliability: Database schema initialized automatically on application startup.

Observability: Structured logging for all requests.

Portability: SQLite database stored inside a Docker volume.

🧪 Makefile Commands
make up → Start the application

make down → Stop containers and remove volumes

make logs → View application logs

make test → Run tests (if added)

🧑‍💻 Setup Used
VS Code + Python + Docker

✨ Author
Devansh


