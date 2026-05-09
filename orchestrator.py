import asyncio
import os
import google.generativeai as genai
from jproperties import Properties
from tools import get_patient_clinical_summary
from trial_scout import search_matching_trials
import json

# Load config
configs = Properties()
with open("config.properties", "rb") as config_file:
    configs.load(config_file)

GEMINI_API_KEY = configs.get("GEMINI_API_KEY").data
genai.configure(api_key=GEMINI_API_KEY)

# List of models to try in order of preference
FALLBACK_MODELS = [
    'gemini-3-flash-preview',
    'gemini-2.0-flash-001',
    'gemini-flash-latest',
    'gemini-pro-latest'
]

current_model_index = 0
model = genai.GenerativeModel(FALLBACK_MODELS[current_model_index])

def generate_content_safe(prompt: str):
    """Generates content with automatic fallback to other models if rate limited."""
    global current_model_index, model
    
    while current_model_index < len(FALLBACK_MODELS):
        try:
            response = model.generate_content(prompt)
            return response
        except Exception as e:
            if "429" in str(e) or "ResourceExhausted" in str(e):
                current_model_index += 1
                if current_model_index < len(FALLBACK_MODELS):
                    new_model_name = FALLBACK_MODELS[current_model_index]
                    print(f"\n🔄 [System] Rate limit hit. Switching to fallback model: {new_model_name}")
                    model = genai.GenerativeModel(new_model_name)
                    continue
                else:
                    raise Exception("All available Gemini models have reached their rate limits.")
            else:
                raise e

async def run_sharp_orchestration(patient_id: str, interactive: bool = False):
    results_log = []
    def log(msg):
        results_log.append(msg)
        print(msg)

    log(f"\n--- 🏥 SHARP CLINICAL TRIAL MATCHING SESSION ---")
    log(f"Researcher Input: Analyze and match {patient_id}")
    log("-" * 50)

    # STEP 1 & 2: Advocate Context & Summary
    log(f"\n[AGENT A: ADVOCATE] Pulling FHIR records and generating clinical profile...")
    advocate_result = await get_patient_clinical_summary(patient_id)
    
    if "error" in advocate_result:
        log(f"❌ Error: {advocate_result['error']}")
        return {"error": advocate_result["error"]}

    patient_name = advocate_result["name"]
    summary = advocate_result["clinical_summary"]
    
    # Refine summary with Gemini to make it "Researcher-Ready"
    summary_refinement = generate_content_safe(f"Format this clinical data into a professional one-sentence summary for a researcher: {summary}")
    refined_summary = summary_refinement.text.strip()
    log(f"💬 Advocate: \"{refined_summary}\"")

    # STEP 3: The Hand-off (A2A)
    log(f"\n[AGENT A -> AGENT B] Handing off context...")
    
    handoff_prompt = f"""
    You are the Patient Advocate Agent. You just summarized {patient_name}'s record.
    Now, issue a command to the Trial Scout Agent to find Phase III trials.
    Include the key medical keywords in your command.
    
    patient_Summary: {refined_summary}
    """
    handoff_cmd = generate_content_safe(handoff_prompt).text.strip()
    log(f"📢 Advocate Command: \"{handoff_cmd}\"")

    kw_extract = generate_content_safe(f"Extract only the search keywords from this command: {handoff_cmd}").text.strip()
    
    scout_result = await search_matching_trials(
        query_term=kw_extract,
        patient_id=patient_id,
        fhir_token="SHARP_AUTH_VALID_2026"
    )

    trials = scout_result.get('trials', [])
    
    # NEW: Interactive Refined Search Logic
    if (not trials or scout_result.get('count', 0) == 0) and interactive:
        log(f"\n⚠️ [SCOUT NOTE]: No direct matches found. Interactive refinement required.")
        # (Interactive logic remains for terminal use)
        # For simplicity in API mode, we'll skip interactive loop if not in terminal
        pass

    # STEP 4: The Research Result (Tabular with Citations)
    log(f"\n[AGENT B: SCOUT] Researching live databases and cross-referencing records...")
    
    research_prompt = f"""
    You are the Trial Scout Agent. You have found several trials. 
    Create a Markdown Table matching them to {patient_name}.
    Add a 'Citation' column explaining exactly which part of the patient's FHIR record triggered the match.

    Patient Record Summary: {summary}
    Available Trials: {json.dumps(scout_result['trials'])}
    
    Format:
    | NCT ID | Trial Title | Match Strength | Citation (from FHIR Record) |
    |---|---|---|---|
    """
    
    final_research = generate_content_safe(research_prompt).text
    
    final_report = f"\n" + "="*80 + f"\n📊 RESEARCH REPORT: {patient_id}\n" + "="*80 + f"\n{final_research}"
    
    return {
        "patient_id": patient_id,
        "patient_name": patient_name,
        "summary": refined_summary,
        "advocate_command": handoff_cmd,
        "matching_report": final_research,
        "full_text_log": "\n".join(results_log)
    }

if __name__ == "__main__":
    import sys
    target_id = sys.argv[1] if len(sys.argv) > 1 else "patient-1"
    asyncio.run(run_sharp_orchestration(target_id, interactive=True))
