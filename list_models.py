import google.generativeai as genai
import os

# Ensure API key is configured
try:
    genai.configure(api_key=os.environ["GEMINI_API_KEY"])
    # List all models and print names that support generateContent
    for m in genai.list_models():
        if 'generateContent' in m.supported_methods:
            print(f"Model Name: {m.name}")
except Exception as e:
    print(f"An error occurred: {e}")
