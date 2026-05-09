# 🏥 SHARP Clinical Trial Matching - API Documentation

This document describes the REST API endpoints available in the **Patient Advocate** MCP server.

## 🚀 Base URL
The server runs locally by default at:
`http://localhost:8000`

---

## 🛠️ Endpoints

### 1. Root / Health Check
**GET** `/`
Checks if the server and the connection to HAPI FHIR are active.

- **Response**: `200 OK`
- **Body**:
  ```json
  {
    "message": "Welcome to the Patient Advocate MCP Server",
    "fhir_url": "http://localhost:8082/fhir"
  }
  ```

---

### 2. Add New Patient
**POST** `/patients`
Creates a new patient record in the HAPI FHIR server along with associated Conditions, Observations (Biomarkers), and Medication Statements.

- **Request Body (JSON)**:
  ```json
  {
    "id": "patient-unique-id",
    "first_name": "John",
    "last_name": "Doe",
    "gender": "male",
    "birth_date": "1980-01-01",
    "condition": "Non-Small Cell Lung Cancer",
    "biomarker": "EGFR Positive",
    "medication": "Osimertinib"
  }
  ```
- **Response**:
  ```json
  {
    "status": "success",
    "message": "Patient patient-unique-id created with clinical records."
  }
  ```

---

### 3. Match Patient (Orchestration)
**GET** `/match/{patient_id}`
Triggers the full **Agent-to-Agent (A2A)** flow. Agent A (Advocate) fetches data and Agent B (Scout) researches matching trials.

- **Parameters**: `patient_id` (string)
- **Response**:
  ```json
  {
    "patient_id": "patient-1",
    "patient_name": "Alice Smith",
    "summary": "76yo male with EGFR+ NSCLC...",
    "advocate_command": "Find Phase III trials for...",
    "matching_report": "| NCT ID | Trial Title | ... |",
    "full_text_log": "..."
  }
  ```

---

### 4. MCP Protocol (SSE)
**GET** `/mcp/sse`
The standard Model Context Protocol endpoint for connecting external AI clients (like Claude or Cursor).

---

## 📘 Interactive Documentation
You can access the interactive **Swagger UI** to test these endpoints directly from your browser at:
`http://localhost:8000/docs`

## 🛠️ Developer Notes
- **CORS**: Enabled for all origins (`*`), allowing direct access from any frontend.
- **Failover**: The `/match` endpoint includes automatic Gemini model failover to handle rate limits gracefully.
