import google.generativeai as genai
from jproperties import Properties

# Load config
configs = Properties()
with open("config.properties", "rb") as config_file:
    configs.load(config_file)

GEMINI_API_KEY = configs.get("GEMINI_API_KEY").data
genai.configure(api_key=GEMINI_API_KEY)

print("Listing available models...")
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(m.name)
