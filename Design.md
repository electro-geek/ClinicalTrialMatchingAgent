# 📐 System Design: SHARP Clinical Trial Matching Agent

## 🏗️ Architecture Overview
The system is designed as a **Distributed Multi-Agent System** using the **Model Context Protocol (MCP)**. It consists of two specialized agents coordinated by a central "Brain" (Gemini 1.5/2.0/3.0).

### High-Level Component Diagram
```mermaid
graph TD
    User([Researcher/Doctor]) -->|Requests Match| Orchestrator[Orchestrator: Gemini Brain]
    Orchestrator -->|Tool Call| AgentA[Agent A: Patient Advocate]
    AgentA -->|FHIR Query| HAPI[HAPI FHIR Server]
    AgentA -->|Returns Summary| Orchestrator
    Orchestrator -->|SHARP Handshake| AgentB[Agent B: Trial Scout]
    AgentB -->|API Query| CTGov[ClinicalTrials.gov API]
    AgentB -->|Returns Research| Orchestrator
    Orchestrator -->|Final Tabular Match| User
```

---

## 🔄 Data Flow & Workflow

### 1. Context Setting & Extraction
When a `patient_id` is provided, the **Orchestrator** activates **Agent A (Patient Advocate)**. Agent A performs a multi-resource fetch from the FHIR server, pulling:
*   `Condition`: Primary and secondary diagnoses.
*   `Observation`: Lab values and genetic biomarkers.
*   `MedicationStatement`: Current treatment protocols.

### 2. The SHARP Handshake (A2A)
The core innovation is the **SHARP (Shared Health Authentication & Resource Propagation)** handshake. Instead of Agent B starting from scratch, Agent A passes a context object:
```json
{
  "patient_id": "patient-1",
  "fhir_token": "SHARP_AUTH_2026",
  "clinical_context": "Stage IV NSCLC, EGFR+"
}
```
This ensures that the **Trial Scout** (Agent B) maintains the "Chain of Trust" and knows exactly what biomarkers to prioritize.

### 3. Deep Research & Feedback Loop
If the Trial Scout finds no direct matches, it doesn't fail. It enters an **Interactive Refinement Loop**:
1.  **Scout Note**: Explains why the current search failed.
2.  **Strategies**: Proposes 3 new research paths (e.g., "Pivot to CAR-T studies").
3.  **Human-in-the-Loop**: The user selects a strategy, and Agent B re-executes the search.

---

## 🛠️ API Design Specification

### Internal Tools (MCP)
| Tool Name | Input | Output | Purpose |
| :--- | :--- | :--- | :--- |
| `get_patient_clinical_summary` | `patient_id` | JSON Summary | Aggregates FHIR data into a clinical profile. |
| `search_matching_trials` | `query_term`, `SHARP_context` | Trial List | Queries external databases with patient context. |

### REST API (Frontend Facing)
#### **`POST /patients`**
Adds a new patient to the ecosystem.
*   **Request**: `id`, `name`, `condition`, `biomarker`, `medication`.
*   **Action**: Creates 4 distinct FHIR resources (Patient, Condition, Observation, MedicationStatement).

#### **`GET /match/{patient_id}`**
The primary entry point for the frontend dashboard.
*   **Response**:
    ```json
    {
      "patient_name": "...",
      "summary": "...",
      "matching_report": "Markdown Table Content",
      "full_log": "A2A Handshake Logs"
    }
    ```

---

## 🛡️ Resilience: Model Failover Logic
To handle the high-load environment of a hackathon, the system implements a **Failover Chain**:
1.  **Attempt 1**: `gemini-3-flash` (Highest performance).
2.  **Catch 429**: If Quota Exceeded...
3.  **Attempt 2**: `gemini-2.0-flash-001`.
4.  **Catch 429**: If Quota Exceeded...
5.  **Final Fallback**: `gemini-1.5-flash-latest`.

This ensures that the "Agentic Magic" never breaks during a live presentation.

---

## 📈 Future Extensions
*   **DICOM Integration**: Agent A could read medical images (X-rays/CT scans) to determine tumor size for staging.
*   **Real FHIR Auth**: Replacing the mock SHARP token with a real SMART-on-FHIR OAuth2 flow.
*   **Location Awareness**: Filtering trials based on the patient's distance from the trial site.
