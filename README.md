# 🤖 Deployment of an AI-Driven Chatbot as a Virtual Assistant Using DevOps

> **Academic Course Project**: B.Tech 3rd Year DevOps Course  
> **Topic**: Containerized Full-Stack AI Chatbot with Observability, CI/CD Pipeline, and Reverse Proxy Deployment.

---

## 📌 Project Overview

This repository houses a production-ready, full-stack **AI-Driven Virtual Assistant Chatbot** integrated with an end-to-end **DevOps Architecture**. The system combines a responsive modern web UI, asynchronous Python FastAPI REST APIs, Google's Gemini LLM (`gemini-3.5-flash-lite`), relational session and conversation history persistence, multi-stage Docker containerization, Nginx reverse proxy load routing, GitHub Actions CI/CD automation, and real-time operational telemetry using Prometheus and Grafana.

---

## 🚀 Key Features

### 💻 Application Features
- **Modern Responsive UI**: Built with React 18, Vite, and Tailwind CSS featuring dark/light aesthetic modes, real-time typing indicators, markdown output rendering, and dynamic chat bubbles.
- **AI Conversational Engine**: Powered by Google Gemini AI API (`gemini-3.5-flash-lite`) via `google-genai` SDK with fallback error handling.
- **Session & Chat History Persistence**: Relational persistence of sessions and messages using SQLite ORM (SQLAlchemy) with clean Pydantic data schemas.
- **Asynchronous REST API**: Fast, typed API built with FastAPI and Uvicorn featuring interactive Swagger OpenAPI documentation (`/docs`).

### 🛠️ DevOps & Infrastructure Features
- **Multi-Stage Docker Containerization**: Optimized multi-stage Docker builds for minimal footprint and enhanced security (non-root users).
- **Container Orchestration**: `docker-compose.yml` (development/testing) and `docker-compose-production.yml` for single-command cluster orchestration.
- **Nginx Ingress Proxy**: High-performance reverse proxy routing `/` to the frontend and `/api` to the backend with CORS isolation and health checks.
- **Automated CI/CD Pipeline**: GitHub Actions workflow (`ci-cd.yml`) automating linting, unit testing (pytest), frontend validation, and multi-architecture Docker image builds.
- **Telemetry & Monitoring**: Prometheus metrics exporter integrated into FastAPI backend, paired with Grafana dashboards for monitoring request latency, CPU/memory, active sessions, and API error rates.
- **Automated Production Deployment**: Modular deployment script (`deploy.sh`) and systemd service unit (`chatbot-docker.service`) for automated host server provisioning.

---

## 🛠️ Tech Stack Breakdown

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Frontend** | React 18, Vite, Tailwind CSS | Single Page Application with dynamic chat UI |
| **Backend** | Python 3.11, FastAPI, Uvicorn | High-performance asynchronous REST API engine |
| **AI Engine** | Google Gemini API (`google-genai`) | Virtual Assistant natural language intelligence |
| **Database** | SQLite + SQLAlchemy ORM | Persistent session & conversation storage |
| **Reverse Proxy** | Nginx | Ingress proxy, rate limiting, and route orchestration |
| **Containerization** | Docker, Docker Compose | Microservice isolation and cluster orchestration |
| **CI/CD** | GitHub Actions | Automated build, test, and container packaging |
| **Observability** | Prometheus, Grafana | App performance telemetry, metrics collection & dashboards |
| **Deployment** | Systemd, Bash Scripts | Production server daemon management & zero-downtime script |

---

## 📂 Repository Structure

```text
.
├── .github/
│   └── workflows/
│       └── ci-cd.yml             # GitHub Actions CI/CD Pipeline
├── backend/                      # Python FastAPI application
│   ├── app/
│   │   ├── api/                  # REST API routes (chat, sessions, health, metrics)
│   │   ├── core/                 # App configuration & Gemini AI client setup
│   │   ├── db/                   # SQLAlchemy database models & connection session
│   │   ├── services/             # Gemini AI prompt management service
│   │   └── main.py               # FastAPI entrypoint & middleware setup
│   ├── tests/                    # Backend pytest suite
│   ├── Dockerfile                # Multi-stage Python backend Dockerfile
│   └── requirements.txt          # Python dependencies
├── frontend/                     # React + Vite frontend application
│   ├── src/                      # Chat components, state hooks, and API client
│   ├── Dockerfile                # Multi-stage Vite -> Nginx frontend Dockerfile
│   └── package.json              # Node.js dependencies
├── nginx/                        # Nginx reverse proxy configuration
│   ├── nginx.conf                # Ingress routing rules & proxy headers
│   └── Dockerfile                # Custom Nginx ingress container
├── monitoring/                   # Observability stack configuration
│   ├── prometheus/               # Prometheus configuration (prometheus.yml)
│   └── grafana/                  # Grafana provisioning & dashboard definitions
├── .env.example                  # Template environment variables configuration
├── chatbot-docker.service        # Systemd daemon service file for production host
├── deploy.sh                     # Automated Ubuntu server deployment script
├── docker-compose.yml            # Multi-container orchestration (Dev/Test)
├── docker-compose-production.yml # Multi-container orchestration (Production)
└── README.md                     # Project documentation
```

---

## 🔗 Key API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Service status and Gemini connectivity check |
| `POST` | `/api/chat` | Send prompt to Virtual Assistant and receive response |
| `GET` | `/api/sessions` | List active chat sessions |
| `GET` | `/api/sessions/{session_id}` | Retrieve chat history for specific session |
| `POST` | `/api/sessions` | Create a new conversation session |
| `DELETE` | `/api/sessions/{session_id}` | Delete a chat session |
| `GET` | `/metrics` | Prometheus operational & telemetry metrics |

---

## 📖 Phase Execution Roadmap

- [x] **Phase 1: Project Planning, Architecture & Folder Structure Initialization**
- [x] **Phase 2: Backend Development (FastAPI, SQLite, Gemini API Integration, Unit Tests)**
- [x] **Phase 3: Frontend Development (React + Vite, Tailwind CSS, Chat UI, API Integration)**
- [x] **Phase 4: Dockerization & Nginx Reverse Proxy Setup**
- [x] **Phase 5: DevOps Telemetry & Monitoring (Prometheus Metrics & Grafana Dashboards)**
- [x] **Phase 6: GitHub Actions CI/CD Pipeline & Cloud Deployment Setup**

---

## ⚙️ Getting Started

### 1. Prerequisites
- [Docker & Docker Compose](https://docs.docker.com/get-docker/) installed
- [Google Gemini API Key](https://aistudio.google.com/)

### 2. Environment Configuration
Clone the repository and copy the sample environment file:
```bash
cp .env.example .env
```
Edit `.env` and set your API key:
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

### 3. Launching with Docker Compose (Recommended)
Build and start all microservices (Frontend, Backend, Nginx, Prometheus, Grafana):
```bash
docker-compose up --build -d
```

Access services locally at:
- **Application Web UI (via Nginx Ingress)**: [http://localhost](http://localhost)
- **FastAPI OpenAPI Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs) or [http://localhost/api/docs](http://localhost/api/docs)
- **Prometheus Telemetry**: [http://localhost:9090](http://localhost:9090)
- **Grafana Monitoring Dashboard**: [http://localhost:3000](http://localhost:3000) (Default credentials: `admin` / `admin`)

---

## 🚀 Production Deployment (Ubuntu Server)

For automated single-script deployment on an Ubuntu server:
```bash
chmod +x deploy.sh
./deploy.sh
```

To manage the background container stack with `systemd`:
```bash
sudo systemctl start chatbot-docker
sudo systemctl status chatbot-docker
```

---

## 🧪 Testing & Verification

Run backend unit tests locally:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pytest
```

---

## 📄 License & Course Information
Developed as part of the **B.Tech 3rd Year DevOps Course** curriculum.

