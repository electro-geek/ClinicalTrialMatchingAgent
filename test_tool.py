import asyncio
from main import get_patient_clinical_summary
import json

async def test():
    print("\n--- TESTING PATIENT ADVOCATE MCP TOOL ---\n")
    
    # Test for a few seeded patients
    test_ids = ["patient-1", "patient-5", "patient-10"]
    
    for p_id in test_ids:
        print(f"Requesting summary for: {p_id}...")
        try:
            result = await get_patient_clinical_summary(p_id)
            
            print(f"RESULT FOR {p_id}:")
            print(f"Summary: {result['clinical_summary']}")
            print("-" * 30)
        except Exception as e:
            print(f"Error testing {p_id}: {e}")

if __name__ == "__main__":
    asyncio.run(test())
