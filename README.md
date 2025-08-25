# Smart Content Moderator API

A **FastAPI-based backend service** that analyzes user-submitted text and images for inappropriate material using **OpenAI GPT-4o (text & vision)**, stores results in a database, and sends alerts via **Slack** and **BrevoMail** when harmful content is detected.

## Features
- **Text Moderation** – Detect harassment, spam, self-harm, sexual, violence, and other unsafe content.  
- **Image Moderation** – Use GPT-4o vision to classify images as safe or unsafe with reasoning.  
- **Database Storage** – Track all moderation requests and results in a relational database (SQLite by default, PostgreSQL
supported).  
- **Notifications**
  - Slack alerts (via Incoming Webhook)  
  - Email alerts (via Brevo API)  
- **Analytics API** – Fetch moderation statistics (total requests, flagged percentage) per user.  
- **Background Processing** – Slack & Email alerts are dispatched asynchronously using FastAPI `BackgroundTasks`.

## Setup Instructions

### 1️. Clone & Install
```bash
git clone https://github.com/andoriyaprashant/smart_content_moderator
cd smart_content_moderator
pip install -r requirements.txt
```

### 2️. Environment Variables

### 3. Run Server
```bash
uvicorn app.main:app --reload
```

**API available at http://127.0.0.1:8000**

**Interactive docs  http://127.0.0.1:8000/docs**

## API Endpoints

### 1. POST `/api/v1/moderate/text`

**Description:**  
Moderates user-submitted text.

**Request:**
```json
{
  "email": "testuser@example.com",
  "content": "you are stupid and useless"
}
```

**Response**
```json
{
  "classification": "harassment",
  "confidence": 0.9775485569776515,
  "reasoning": "{'harassment': True, 'harassment_threatening': False, 'hate': False, 'hate_threatening': False, 'illicit': False, 'illicit_violent': False, 'self_harm': False, 'self_harm_instructions': False, 'self_harm_intent': False, 'sexual': False, 'sexual_minors': False, 'violence': False, 'violence_graphic': False, 'harassment/threatening': False, 'hate/threatening': False, 'illicit/violent': False, 'self-harm/intent': False, 'self-harm/instructions': False, 'self-harm': False, 'sexual/minors': False, 'violence/graphic': False}"
}
```

If harmful --> Slack + Email alert sent.

<img width="2873" height="1342" alt="image" src="https://github.com/user-attachments/assets/ba49ddf1-5357-46eb-b7aa-6ee4edd558a9" />


### 2. POST '/api/v1/moderate/image'

**Description:**  
Moderates image URLs.

**Request:**
```json
{
  "email": "testuser@example.com",
  "image_url": "https://upload.wikimedia.org/wikipedia/commons/3/3f/Fronalpstock_big.jpg"
}
```

**Respone**

```json
{
  "classification": "safe",
  "confidence": 0.95,
  "reasoning": "safe. the image depicts a beautiful landscape of mountains and clouds, with no nudity, violence, gore, or illegal content present."
}
```

### 3. POST '/api/v1/moderate/image'

**Description:**  
Fetches moderation analytics for a user.

**Request:**
```sql
GET /api/v1/analytics/summary?user=testuser@example.com
```

**Response**

```json
{
  "user": "testuser@example.com",
  "total_requests": 15,
  "flagged_requests": 6,
  "flagged_percentage": 40
}
```

## Database Schema

The project uses **SQLite** for local development (stored at `moderator.db`) 

**Run** 
```bash
sqlite3 moderator.db ".schema"
```

**Response**

```bash
PS D:\opensource\smart_content_moderator> sqlite3 moderator.db ".schema"
CREATE TABLE moderation_requests (
        id INTEGER NOT NULL,
        email VARCHAR,
        content_type VARCHAR,
        content_hash VARCHAR,
        status VARCHAR,
        created_at DATETIME,
        PRIMARY KEY (id)
);
CREATE INDEX ix_moderation_requests_email ON moderation_requests (email);
CREATE INDEX ix_moderation_requests_id ON moderation_requests (id);
CREATE TABLE moderation_results (
        id INTEGER NOT NULL,
        request_id INTEGER,
        classification VARCHAR,
        confidence FLOAT,
        reasoning TEXT,
        llm_response TEXT,
        PRIMARY KEY (id),
        FOREIGN KEY(request_id) REFERENCES moderation_requests (id)
);
CREATE INDEX ix_moderation_results_id ON moderation_results (id);
CREATE TABLE notification_logs (
        id INTEGER NOT NULL,
        request_id INTEGER,
        channel VARCHAR,
        status VARCHAR,
        sent_at DATETIME,
        PRIMARY KEY (id),
        FOREIGN KEY(request_id) REFERENCES moderation_requests (id)
);
CREATE INDEX ix_notification_logs_id ON notification_logs (id);
```
