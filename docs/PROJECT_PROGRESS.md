# Proofly: Project Progress Summary

This document outlines the recent technical achievements, configurations, and debugging steps performed to set up and stabilize the Proofly application (Frontend, Backend, and AI Service).

## 1. Authentication & Frontend
* **Google OAuth & Supabase Integration:** Successfully configured and verified the Google OAuth client. Enabled Google as an authentication provider in the Supabase dashboard and ensured the `signInWithOAuth` flow correctly redirects users to the `/research` page after successful login.
* **UI/UX Modernization:** Applied premium, modern aesthetic updates to the Next.js frontend. This included deep dark mode themes, radial gradients, glassmorphism effects, and micro-animations in `globals.css`.
* **Typography:** Integrated `Inter` and `Outfit` fonts using `next/font/google` and mapped them to Tailwind CSS variables (`--font-sans` and `--font-display`).
* **Tailwind Fixes:** Diagnosed and fixed build errors related to missing custom utility classes (e.g., `font-display`).

## 2. Cloud Database Migration (Supabase)
* **Transition to Cloud:** Migrated the Spring Boot backend from using a local Dockerized PostgreSQL instance to a live, cloud-hosted Supabase PostgreSQL database.
* **IPv4/IPv6 Networking Fixes:** Diagnosed `UnknownHostException` errors caused by Supabase deprecating direct IPv4 connections. Transitioned the backend to use the **Supabase Session Connection Pooler** (PgBouncer) for IPv4 compatibility.
* **Credential Debugging:** 
  * Fixed issues where the connection pooler required the project reference in the username (`postgres.icjolsqcnlanbqvgsylw`).
  * Fixed authentication failures caused by URL-encoding characters (like `%40` instead of `@`) in the `.env` file.
* **Startup Scripts:** Updated both `start-backend.bat` (Windows) and `start-backend.sh` (Git Bash) to correctly parse and export `.env` variables before launching Spring Boot, ensuring the backend actually uses the remote database credentials.
* **Schema Migrations:** Verified that Spring Boot successfully connected to the cloud DB and executed all Flyway database migrations to build the initial schema.

## 3. Microservices & AI Pipeline
* **Docker Networking:** Configured the `docker-compose.yml` file so the FastAPI AI Service (`proofly-ai-service`) running in Docker can successfully communicate with the Spring Boot backend running on the host machine using `http://host.docker.internal:8080`.
* **Health Checks:** Verified that the AI Service is actively running (via Uvicorn) and that the Spring Boot backend is healthy and responding at `/actuator/health`.
* **Pipeline Tracing:** Began investigating the LangGraph research pipeline to diagnose jobs getting stuck in the "Product identified — IN PROGRESS" state. Confirmed that the backend successfully creates the job and identified that the next step is tracing the dispatch flow between the backend's Redis queue and the AI service.

## Next Steps
* **End-to-End Pipeline Fix:** Submit a fresh research job from the UI (now that the cloud DB is fully operational) and trace the execution logs across both the Spring Boot dispatcher and the Python AI service to fix the stalled pipeline.
