import asyncio
import sys
from orchestrator import run_sharp_orchestration

async def main():
    print("\n" + "="*80)
    print("🌟 WELCOME TO THE SHARP CLINICAL TRIAL MATCHING SYSTEM 🌟")
    print("="*80)
    print("Available Test Patients: patient-1, patient-2, ..., patient-10")
    
    try:
        # Step 1: Context Setting via Terminal Input
        patient_id = input("\n👉 Enter the Patient ID to analyze (e.g., patient-1): ").strip()
        
        if not patient_id:
            print("❌ No Patient ID provided. Exiting.")
            return

        # Run the multi-agent magic
        result = await run_sharp_orchestration(patient_id)
        
        if result and "matching_report" in result:
            print(f"\n" + "="*80)
            print(f"📊 FINAL RESEARCH REPORT: {patient_id}")
            print("="*80)
            print(result["matching_report"])
        elif "error" in result:
            print(f"❌ Orchestration failed: {result['error']}")
        
    except KeyboardInterrupt:
        print("\n\n👋 Session ended by researcher.")
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
    finally:
        print("\n" + "="*80)
        print("💡 SHARP Context Propagation Complete.")
        print("="*80 + "\n")

if __name__ == "__main__":
    asyncio.run(main())
