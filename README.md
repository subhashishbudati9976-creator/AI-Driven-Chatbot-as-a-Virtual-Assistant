# Deployment of an AI-Driven Chatbot as a Virtual Assistant Using DevOps

> **Academic Course Project**: B.Tech 3rd Year DevOps Course  
> **Topic**: Containerized Full-Stack AI Chatbot with Observability, CI/CD Pipeline, and Reverse Proxy Deployment.

---

## 📌 Project Overview

This repository contains a full-stack, AI-powered Virtual Assistant Chatbot system integrated with an end-to-end DevOps workflow. The system combines modern frontend web technology, asynchronous backend REST APIs, integration with Google's Gemini LLM engine, relational conversation storage, container orchestration, reverse proxy load distribution, continuous integration, and real-time operational telemetry monitoring.

---

## 🚀 Key Features

### Application Features
- **Modern User Interface**: Responsive React (Vite) interface styled with Tailwind CSS, supporting typing indicators, dark/light aesthetics, and dynamic chat bubbles.
- **AI-Driven Conversational Intelligence**: Integrated with **Google Gemini API** (`gemini-3.5-flash-lite`) for real-time natural language responses.
- **Session & History Management**: Relational persistence of user sessions and chat logs using **SQLite** (ORM via **SQLAlchemy**).
- **Asynchronous REST API**: Fast, typed RESTful architecture powered by **FastAPI** and **Pydantic**.

### DevOps & Infrastructure Features
- **Containerization**: Multi-stage Dockerfiles for both Frontend (Vite -> Nginx) and Backend (FastAPI Python).
- **Container Orchestration**: Production-ready `docker-compose.yml` for unified cluster bring-up.
- **Reverse Proxy**: Nginx ingress server handling frontend routing and `/api` proxying with CORS isolation.
- **Automated CI/CD Pipeline**: GitHub Actions workflow testing code, running linter checks, and validating Docker builds.
- **Observability & Telemetry**: Integrated **Prometheus** metrics exporter and **Grafana** visualization dashboard.

---

## 🛠️ Tech Stack Breakdown

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Frontend** | React, Vite, Tailwind CSS | High-performance SPA with modern UI |
| **Backend** | Python 3.11, FastAPI, Uvicorn | Async web framework for REST API |
| **AI Model** | Google Gemini API (`google-genai`) | Virtual Assistant intelligence |
| **Database** | SQLite + SQLAlchemy ORM | Local persistence with easy upgrade path |
| **Proxy** | Nginx | Reverse proxy & web server |
| **Containers**| Docker, Docker Compose | Microservices isolation & execution |
| **CI/CD** | GitHub Actions | Automated build, test, and container packaging |
| **Monitoring**| Prometheus, Grafana | App performance metrics & visualization |

---

## 📁 Repository Structure

```text
.
├── .github/workflows/ci-cd.yml # Continuous Integration / Deployment pipeline
├── backend/                    # FastAPI application, DB models, Gemini API service
├── frontend/                   # React + Vite + Tailwind CSS frontend application
├── nginx/                      # Nginx reverse proxy configuration & container build
├── monitoring/                 # Prometheus scrape configs & Grafana dashboards
├── .env.example                # Template environment configuration
├── .gitignore                  # Ignored paths and secrets
├── docker-compose.yml          # Multi-container orchestration definition
└── README.md                   # Project documentation
```

---

## 📖 Phase Execution Roadmap

- [x] **Phase 1: Project Planning, Architecture & Folder Structure Initialization**
- [ ] **Phase 2: Backend Development (FastAPI, SQLite, Gemini API Integration, Unit Tests)**
- [ ] **Phase 3: Frontend Development (React + Vite, Tailwind CSS, Chat UI, API Integration)**
- [ ] **Phase 4: Dockerization & Nginx Reverse Proxy Setup**
- [ ] **Phase 5: DevOps Telemetry & Monitoring (Prometheus Metrics & Grafana Dashboards)**
- [ ] **Phase 6: GitHub Actions CI/CD Pipeline & Cloud Deployment Setup**

---

## 🔑 Getting Started (Development Setup)

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd <repository-folder>
   ```

2. **Set up Environment Variables:**
   ```bash
   cp .env.example .env
   ```
   *Edit `.env` to include your `GEMINI_API_KEY` from Google AI Studio.*

3. **Execution Options:**
   - **Local Development**: Run backend with `uvicorn` and frontend with `npm run dev`.
   - **Docker Compose (Recommended)**: `docker-compose up --build`
