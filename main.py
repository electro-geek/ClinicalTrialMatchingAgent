import asyncio
from typing import List, Dict, Any
from fastapi import FastAPI
from fastmcp import FastMCP
from fhirpy import AsyncFHIRClient
from jproperties import Properties
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load configuration
configs = Properties()
try:
    with open("config.properties", "rb") as config_file:
        configs.load(config_file)
except FileNotFoundError:
    logger.warning("config.properties not found, using default values")

from tools import fhir_client, get_patient_clinical_summary, FHIR_BASE_URL

# Initialize MCP
SERVER_NAME = configs.get("mcp.server_name", "Patient Advocate").data
mcp = FastMCP(SERVER_NAME)

@mcp.tool()
async def get_patient_clinical_summary_tool(patient_id: str) -> Dict[str, Any]:
    """Fetches a patient's clinical summary from the FHIR server."""
    return await get_patient_clinical_summary(patient_id)

# FastAPI App
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from orchestrator import run_sharp_orchestration

app = FastAPI(title=f"{SERVER_NAME} API")

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PatientData(BaseModel):
    id: str
    first_name: str
    last_name: str
    gender: str
    birth_date: str
    condition: str
    biomarker: str
    medication: str

@app.get("/")
async def root():
    return {"message": f"Welcome to the {SERVER_NAME} MCP Server", "fhir_url": FHIR_BASE_URL}

@app.post("/patients")
async def create_patient(data: PatientData):
    """API Endpoint to add a new patient and clinical data to FHIR."""
    try:
        # 1. Create Patient
        patient = fhir_client.resource("Patient", id=data.id)
        patient.name = [{"family": data.last_name, "given": [data.first_name]}]
        patient.gender = data.gender
        patient.birthDate = data.birth_date
        await patient.save()
        
        # 2. Condition
        cond = fhir_client.resource("Condition")
        cond.subject = {"reference": f"Patient/{data.id}"}
        cond.code = {"text": data.condition, "coding": [{"display": data.condition}]}
        await cond.save()
        
        # 3. Observation
        obs = fhir_client.resource("Observation")
        obs.subject = {"reference": f"Patient/{data.id}"}
        obs.status = "final"
        obs.code = {"text": "Clinical Biomarker"}
        obs.valueString = data.biomarker
        await obs.save()
        
        # 4. Medication
        med = fhir_client.resource("MedicationStatement")
        med.subject = {"reference": f"Patient/{data.id}"}
        med.status = "active"
        med.medicationCodeableConcept = {"text": data.medication}
        await med.save()

        return {"status": "success", "message": f"Patient {data.id} created with clinical records."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/match/{patient_id}")
async def match_patient(patient_id: str):
    """API Endpoint to run the full A2A matching flow for a patient."""
    result = await run_sharp_orchestration(patient_id)
    return result

# Mount MCP onto FastAPI
# This allows the MCP protocol to be served via SSE/HTTP
mcp_app = mcp.http_app(path="/mcp")
app.mount("/mcp", mcp_app)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
