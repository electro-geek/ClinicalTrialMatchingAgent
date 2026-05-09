import asyncio
from typing import List, Dict, Any
from fhirpy import AsyncFHIRClient
from jproperties import Properties
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ClinicalTools")

# Load configuration
configs = Properties()
try:
    with open("config.properties", "rb") as config_file:
        configs.load(config_file)
except FileNotFoundError:
    logger.warning("config.properties not found, using default values")

FHIR_BASE_URL = configs.get("fhir.base_url", "http://localhost:8082/fhir").data
fhir_client = AsyncFHIRClient(FHIR_BASE_URL)

async def fetch_resources(patient_id: str, resource_type: str) -> List[Any]:
    """Fetch resources of a specific type for a patient."""
    try:
        resources = await fhir_client.resources(resource_type).search(patient=f"Patient/{patient_id}").fetch()
        return resources
    except Exception as e:
        logger.error(f"Error fetching {resource_type} for patient {patient_id}: {e}")
        try:
            resources = await fhir_client.resources(resource_type).search(subject=f"Patient/{patient_id}").fetch()
            return resources
        except Exception as e2:
            return []

async def get_patient_clinical_summary(patient_id: str) -> Dict[str, Any]:
    """Fetches a patient's clinical records and returns a structured summary."""
    logger.info(f"Generating clinical summary for patient: {patient_id}")
    
    try:
        patient = await fhir_client.resources("Patient").search(_id=patient_id).first()
        if not patient:
            return {"error": f"Patient with ID {patient_id} not found."}
        
        gender = patient.get("gender", "unknown")
        birth_date = patient.get("birthDate", "unknown")
        name_list = patient.get("name", [])
        name = "Unknown"
        if name_list:
            family = name_list[0].get("family", "")
            given = " ".join(name_list[0].get("given", []))
            name = f"{given} {family}".strip()
    except Exception as e:
        logger.error(f"Error fetching patient: {e}")
        return {"error": "Failed to fetch patient base records."}

    # Fetch clinical data
    conditions = await fetch_resources(patient_id, "Condition")
    observations = await fetch_resources(patient_id, "Observation")
    medications = await fetch_resources(patient_id, "MedicationStatement")

    # Calculate Age
    age_str = "unknown age"
    if birth_date != "unknown":
        try:
            from datetime import datetime
            birth_year = int(birth_date.split("-")[0])
            current_year = datetime.now().year
            age_str = f"{current_year - birth_year}yo"
        except:
            pass

    diagnoses = [c.get("code", {}).get("text") or (c.get("code", {}).get("coding", [{}])[0].get("display")) or "Unknown" for c in conditions]
    
    labs = []
    for o in observations:
        code_display = o.get("code", {}).get("text") or (o.get("code", {}).get("coding", [{}])[0].get("display")) or "Unknown"
        value = o.get("valueQuantity", {}).get("value")
        unit = o.get("valueQuantity", {}).get("unit", "")
        if value is not None:
            labs.append(f"{code_display}: {value} {unit}")
        else:
            value_str = o.get("valueString") or o.get("valueCodeableConcept", {}).get("text")
            if value_str: labs.append(f"{code_display}: {value_str}")

    meds = [m.get("medicationCodeableConcept", {}).get("text") or (m.get("medicationCodeableConcept", {}).get("coding", [{}])[0].get("display")) or "Unknown" for m in medications]

    full_summary = f"{age_str} {gender}, " + ", ".join(diagnoses + labs[:3] + [f"Meds: {', '.join(meds[:2])}" if meds else ""])

    return {
        "patient_id": patient_id,
        "name": name,
        "clinical_summary": full_summary,
        "raw_data": {"age": age_str, "gender": gender, "diagnoses": diagnoses, "recent_labs": labs, "medications": meds}
    }
