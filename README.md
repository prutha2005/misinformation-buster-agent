# 🛡️ The Misinformation Buster

**Track:** Agents for Good  
**Event:** Google AI Agents Intensive Capstone 2025

## 📖 The Problem
Misinformation spreads 6x faster than facts on social media. Average users don't have time to cross-reference multiple sources to verify every headline they see.

## 💡 The Solution
A "Fact-Checker Agent" that automates the research process. It acts as a concierge for truth, taking a claim, finding reputable sources, and providing a scored verdict in seconds.

## ⚙️ Architecture
I implemented a **Multi-Agent System** using **Gemini 1.5 Flash**:

1.  **The Researcher Agent:** 
    - Analyzes the user's claim.
    - Uses a **Custom Tool** (DuckDuckGo Search) to fetch live data from the web.
2.  **The Judge Agent:**
    - Reads the raw search results.
    - Assigns a "Truth Score" and generates a citation-backed verdict.
3.  **Memory:**
    - The app uses Session State to remember previous queries in the conversation.

## 🚀 How to Run
1. Clone the repo.
2. `pip install -r requirements.txt`
3. Add your `GOOGLE_API_KEY` to a `.env` file.
4. Run: `streamlit run app.py`