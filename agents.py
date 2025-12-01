import google.generativeai as genai
from duckduckgo_search import DDGS
import os
from dotenv import load_dotenv

# --- 1. SECURE AUTHENTICATION ---
load_dotenv() # Load the .env file
MY_API_KEY = os.getenv("GOOGLE_API_KEY")

if not MY_API_KEY:
    # Fallback for Streamlit Cloud deployment (Secrets)
    if "GOOGLE_API_KEY" in os.environ:
        MY_API_KEY = os.environ["GOOGLE_API_KEY"]
    else:
        print("❌ ERROR: API Key not found. Check your .env file.")

genai.configure(api_key=MY_API_KEY)

# --- 2. SMART MODEL SELECTOR ---
def get_valid_model():
    try:
        all_models = []
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                all_models.append(m.name)
        
        # Filter out experimental/vision models
        for name in all_models:
            if "exp" not in name and "2.5" not in name and "vision" not in name:
                return name
        return "models/gemini-1.5-flash" # Default
    except:
        return "models/gemini-1.5-flash"

MODEL_NAME = get_valid_model()

# --- TOOL: WEB SEARCH ---
def search_web(query):
    try:
        results = DDGS().text(query, max_results=3)
        context = ""
        if results:
            for r in results:
                context += f"SOURCE: {r['title']}\nURL: {r['href']}\nCONTENT: {r['body']}\n\n"
        else:
            context = "No search results found."
        return context
    except Exception as e:
        return f"Error during search: {str(e)}"

# --- AGENT 1: RESEARCHER ---
def researcher_agent(user_claim):
    try:
        model = genai.GenerativeModel(MODEL_NAME)
        prompt = f"Researcher. Claim: '{user_claim}'. Output: ONE search query. No quotes."
        response = model.generate_content(prompt)
        search_query = response.text.strip()
        search_results = search_web(search_query)
        return search_query, search_results
    except Exception as e:
        return "Error", f"API ERROR: {str(e)}"

# --- AGENT 2: JUDGE ---
def fact_checker_agent(claim, evidence):
    try:
        model = genai.GenerativeModel(MODEL_NAME)
        prompt = f"Judge. Claim: '{claim}'. Evidence: {evidence}. Output: 1. Truth Score 2. Verdict 3. Sources"
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"API ERROR: {str(e)}"