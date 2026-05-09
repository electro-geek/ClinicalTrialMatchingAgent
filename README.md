# 🏥 SHARP Clinical Trial Matching Agent

<p align="center">
  <img src="https://raw.githubusercontent.com/electro-geek/ClinicalTrialMatchingAgent/main/logo.png" width="300" alt="SHARP Logo">
</p>

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Google Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)
![Anthropic MCP](https://img.shields.io/badge/Anthropic%20MCP-D97757?style=for-the-badge&logo=anthropic&logoColor=white)
![HL7 FHIR](https://img.shields.io/badge/HL7%20FHIR- flame?style=for-the-badge&logo=fire&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

### *Accelerating Life-Saving Research through Multi-Agent Intelligence*

## 🌟 Overview
The **SHARP Clinical Trial Matching Agent** is a next-generation medical research platform built on the **Model Context Protocol (MCP)**. It leverages a dual-agent architecture to bridge the gap between complex patient medical records (FHIR) and the vast world of clinical trials. 

By implementing the **SHARP (Shared Health Authentication & Resource Propagation)** framework, this system ensures that patient context and authorization are seamlessly shared between AI agents, enabling "Agent-to-Agent" (A2A) handshakes that feel human-like and medically precise.

---

## 🩺 Who is this for?

### 1. For Doctors & Clinicians
*   **Problem**: Doctors spend hours manually scouring `clinicaltrials.gov` for matching studies for their rare-disease patients.
*   **Solution**: The **Patient Advocate Agent** automatically synthesizes a patient's entire FHIR history (diagnoses, biomarkers, medications) into a research-ready profile and hands it off to a specialist scout.

### 2. For Clinical Researchers
*   **Problem**: High attrition rates in trials due to poor patient matching.
*   **Solution**: Precise biomarker-level matching (e.g., matching a specific *EGFR* mutation status to a targeted *Osimertinib* trial) using AI that cites its sources directly from the medical record.

### 3. For Patients
*   **Problem**: Patients often don't know they are eligible for life-saving experimental treatments.
*   **Solution**: A "Patient Advocate" that works 24/7 to find matches as soon as new trials are posted or their records are updated.

---

## 🚀 Key Features
*   **Dual-Agent Orchestration**: 
    *   **Agent A (The Advocate)**: Reads and summarizes FHIR data.
    *   **Agent B (The Scout)**: Queries the live ClinicalTrials.gov API and filters for recruiting Phase III studies.
*   **SHARP Handshake**: Real-time context propagation ensuring that "The Scout" always knows which patient it is researching without re-asking.
*   **Automated Model Failover**: Built-in resilience that automatically switches between Gemini models (3 Flash, 2.0, 1.5) to bypass API rate limits.
*   **Dual-Interface**: Full interactive terminal experience for researchers and a REST API for frontend integration.

---

## 🛠️ Technical Stack
*   **Intelligence**: Google Gemini 1.5/2.0/3.0 (Flash & Pro)
*   **Protocol**: Anthropic Model Context Protocol (MCP)
*   **Data Standard**: HL7 FHIR (HAPI FHIR Server)
*   **Backend**: Python 3.10+, FastAPI, Uvicorn
*   **Communication**: SHARP Framework (Context-Aware A2A)

---

## ⚙️ Setup & Installation

### 1. Prerequisites
*   Python 3.10 or higher.
*   A running HAPI FHIR server (Local or Cloud).
    ```bash
    docker run -p 8082:8080 hapiproject/hapi:latest
    ```
*   A Google Gemini API Key.

### 2. Install Dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configuration
Update `config.properties` with your credentials:
```properties
fhir.base_url = http://localhost:8082/fhir
GEMINI_API_KEY = YOUR_API_KEY_HERE
```

---

## 🏃 How to Run

### Option A: The Terminal Experience (Interactive)
Run the unifying agent script to see the A2A handshake in action:
```bash
./venv/bin/python run_agent.py
```
*Input any patient ID (e.g., `patient-1` to `patient-10`) to trigger the flow.*

### Option B: The API Mode (For Frontend)
Start the FastAPI server:
```bash
./venv/bin/python main.py
```
*Access the interactive API docs at `http://localhost:8000/docs`.*

### Option C: Seed Test Data
If your FHIR server is empty, populate it with 10 diverse medical profiles:
```bash
./venv/bin/python seed_test_data.py
```

---

## 📂 Project Structure
*   `main.py`: The FastAPI & Patient Advocate MCP Server.
*   `trial_scout.py`: The external search MCP Server.
*   `orchestrator.py`: The "Brain" that manages Agent-to-Agent communication.
*   `tools.py`: Core FHIR data extraction and summary logic.
*   `run_agent.py`: Interactive CLI entry point.
*   `config.properties`: Centralized system configuration.

---

## 💡 The SHARP Vision
This project isn't just a tool; it's a demonstration of how **Agentic AI** can handle sensitive health data with authorized context propagation. By using **SHARP**, we ensure that healthcare remains private, interoperable, and incredibly efficient.
