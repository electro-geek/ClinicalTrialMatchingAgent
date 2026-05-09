import asyncio
from fhirpy import AsyncFHIRClient
import logging
import random

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Medical profiles for diversity
PROFILES = [
    {"condition": "Non-Small Cell Lung Cancer", "stage": "Stage IV", "bio": "EGFR positive", "med": "Osimertinib"},
    {"condition": "Breast Cancer", "stage": "Stage II", "bio": "HER2 positive", "med": "Trastuzumab"},
    {"condition": "Type 2 Diabetes", "stage": "Chronic", "bio": "HbA1c 8.5%", "med": "Metformin"},
    {"condition": "Chronic Myeloid Leukemia", "stage": "Chronic Phase", "bio": "BCR-ABL positive", "med": "Imatinib"},
    {"condition": "Pancreatic Adenocarcinoma", "stage": "Stage III", "bio": "KRAS mutation", "med": "Gemcitabine"},
    {"condition": "Colorectal Cancer", "stage": "Stage IV", "bio": "MSI-High", "med": "Pembrolizumab"},
    {"condition": "Multiple Myeloma", "stage": "Relapsed", "bio": "CD38 positive", "med": "Daratumumab"},
    {"condition": "Asthma", "stage": "Severe Persistent", "bio": "High Eosinophils", "med": "Mepolizumab"},
    {"condition": "Rheumatoid Arthritis", "stage": "Moderate", "bio": "Anti-CCP positive", "med": "Methotrexate"},
    {"condition": "Prostate Cancer", "stage": "Metastatic", "bio": "PSA 15.0 ng/mL", "med": "Enzalutamide"}
]

async def seed():
    fhir_url = "http://localhost:8082/fhir"
    client = AsyncFHIRClient(fhir_url)
    logger.info(f"Seeding 10 patients to {fhir_url}...")

    names = ["Alice", "Bob", "Charlie", "Diana", "Edward", "Fiona", "George", "Hannah", "Ian", "Julia"]
    families = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"]

    for i in range(10):
        p_id = f"patient-{i+1}"
        profile = PROFILES[i]
        
        # 1. Create Patient
        patient = client.resource("Patient", id=p_id)
        patient.name = [{"family": families[i], "given": [names[i]]}]
        patient.gender = "male" if i % 2 == 0 else "female"
        patient.birthDate = f"{1950 + i}-0{ (i%9)+1 }-15"
        await patient.save()
        
        # 2. Condition
        cond = client.resource("Condition")
        cond.subject = {"reference": f"Patient/{p_id}"}
        cond.code = {"text": profile["condition"], "coding": [{"display": f"{profile['stage']} {profile['condition']}"}]}
        await cond.save()
        
        # 3. Observation (Biomarker)
        obs = client.resource("Observation")
        obs.subject = {"reference": f"Patient/{p_id}"}
        obs.status = "final"
        obs.code = {"text": "Key Biomarker"}
        obs.valueString = profile["bio"]
        await obs.save()
        
        # 4. Medication
        med = client.resource("MedicationStatement")
        med.subject = {"reference": f"Patient/{p_id}"}
        med.status = "active"
        med.medicationCodeableConcept = {"text": profile["med"]}
        await med.save()
        
        logger.info(f"Seeded {p_id}: {names[i]} {families[i]} with {profile['condition']}")

    print("\n" + "="*50)
    print("SUCCESS: 10 diverse patients seeded.")
    print("Test IDs: patient-1, patient-2, ..., patient-10")
    print("="*50)

if __name__ == "__main__":
    asyncio.run(seed())
