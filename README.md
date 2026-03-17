# EduCheck AI – National Education Verification Portal

![Status](https://img.shields.io/badge/Status-Production%20Ready-green)
![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Flask](https://img.shields.io/badge/Flask-3.0+-lightgrey)

EduCheck AI is an AI-powered web platform designed to combat educational misinformation in India.  
It verifies scholarships, exam notices, education schemes, and job offers using AI analysis combined with official government data sources.

---

# Overview

Educational scams and fake schemes are spreading rapidly through social media and messaging platforms.  
EduCheck AI helps students and parents instantly verify educational claims using trusted sources and intelligent analysis.

Example claim:

"Free laptop scheme for all students"

EduCheck AI analyzes the claim and returns one of the following:

- Verified
- Fake
- Misleading
- Unverified

---

# Key Features

- Real-time misinformation detection using multiple official sources
- Multilingual support (English, Hindi, Marathi, Tamil, Telugu, Bengali)
- Voice-to-voice verification pipeline
- Government-style UI similar to DigiLocker and NSP portals
- Offline scam detection using 1000+ scam patterns
- Redis caching for faster responses
- Security hardened with rate limiting and input sanitization
- Deployment ready for Docker and major cloud platforms

---

# Project Architecture

```
EduCheck AI
│
├── backend
│   ├── app
│   │   ├── main.py
│   │   ├── config.py
│   │
│   │   ├── routers
│   │   │   ├── verify.py
│   │   │   └── auth.py
│   │
│   │   ├── services
│   │   │   ├── verification_engine.py
│   │   │   ├── api_connectors.py
│   │   │   ├── explanation_generator.py
│   │   │   ├── claim_extractor.py
│   │   │   └── web_search_service.py
│   │
│   │   ├── models
│   │   │   ├── database.py
│   │   │   └── auth.py
│   │
│   │   ├── utils
│   │   │   └── cache.py
│   │
│   │   └── data
│   │       └── scam_database.json
│
├── frontend
│   ├── templates
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── verification.html
│   │   ├── voice_input.html
│   │   ├── result.html
│   │   ├── admin.html
│   │   ├── login.html
│   │   ├── resources.html
│   │   └── contact.html
│
│   └── static
│       ├── css
│       │   ├── gov_theme.css
│       │   └── style.css
│       │
│       ├── js
│       │   ├── main.js
│       │   └── login.js
│       │
│       └── images
│
├── run.py
├── Dockerfile
├── Procfile
├── start.bat
├── start.sh
└── README.md
```

---

# Quick Start

## Prerequisites

- Python 3.10+
- Redis (optional)
- PostgreSQL (optional)

---

# Installation

### Clone Repository

```bash
git clone https://github.com/your-username/educheck-ai.git
cd educheck-ai
```

### Create Virtual Environment

```bash
python -m venv venv
```

Activate environment

Windows

```bash
venv\Scripts\activate
```

Linux / Mac

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r backend/requirements.txt
```

### Configure Environment Variables

Create a `.env` file

```
SECRET_KEY=your_secret_key
DATABASE_URL=sqlite:///educheck.db
REDIS_URL=redis://localhost:6379/0
GOOGLE_FACT_CHECK_API_KEY=your_api_key
UGC_API_KEY=your_ugc_key
GOOGLE_SEARCH_API_KEY=your_search_api
GOOGLE_SEARCH_ENGINE_ID=your_engine_id
NEWS_API_KEY=your_news_api
```

### Run Application

```bash
python run.py
```

Open in browser

```
http://localhost:5000
```

---

# Quick Start (3 Commands)

```bash
pip install flask flask-cors flask-sqlalchemy redis requests python-dotenv
python run.py
```

Open

```
http://localhost:5000
```

---

# API Documentation

## Base URL

Development

```
http://localhost:5000
```

Production

```
https://your-domain.com
```

---

# Verify Claim API

Endpoint

```
POST /api/check
```

Request

```json
{
  "text": "Free laptop scheme for all students",
  "language": "en"
}
```

Response

```json
{
  "claim": "Free laptop scheme for all students",
  "status": "Fake",
  "confidence_score": 0.95,
  "scam_probability": 0.98,
  "explanation": "This claim contains common scam patterns",
  "sources": [
    {
      "name": "Scam Database",
      "url": "#",
      "reliability": "High"
    }
  ]
}
```

---

# Status Codes

| Code | Meaning |
|-----|------|
| 200 | Success |
| 400 | Bad Request |
| 429 | Too Many Requests |
| 500 | Internal Server Error |

---

# Supported Languages

| Language | Code | Status |
|------|------|------|
| English | en | Full |
| Hindi | hi | Full |
| Marathi | mr | Full |
| Tamil | ta | Partial |
| Telugu | te | Partial |
| Bengali | bn | Partial |

---

# Docker Deployment

Build image

```bash
docker build -t educheck-ai .
```

Run container

```bash
docker run -p 5000:5000 educheck-ai
```

---

# Security Features

- Input Sanitization
- Rate Limiting
- Secure Headers
- API Key Protection
- SQL Injection Protection
- Authentication System

---

# Testing

Run test scripts

```bash
python quick_test.py
python test_multilingual.py
python test_web_search.py
```

---

# Performance

| Metric | Value |
|------|------|
| Response Time | < 2 seconds |
| Concurrent Users | 100+ |
| Cache Hit Rate | ~80% |
| Scam Patterns | 1000+ |

---

# Development

Code formatting

```bash
pip install black flake8
black backend/
flake8 backend/
```

---

# Contributing

Steps

1. Fork repository
2. Create new branch

```bash
git checkout -b feature/new-feature
```

3. Commit changes

```bash
git commit -m "feat: add new feature"
```

4. Push branch

```bash
git push origin feature/new-feature
```

5. Open pull request

---

# License

MIT License

---

# Acknowledgements

- Ministry of Education India
- UGC
- AICTE
- CBSE
- IndicBERT
- Open Source Community

---

# Tech Stack

Backend
- Python
- Flask

Database
- SQLite
- PostgreSQL
- Redis

Frontend
- HTML
- CSS
- JavaScript
- Jinja2

APIs
- Google Fact Check
- UGC
- CBSE
- NSP

Deployment
- Docker
- Heroku
- Railway
- Render
- AWS
- GCP

---

# Project Information

Version: 1.0.0  
Status: Production Ready  
Last Updated: November 2025
