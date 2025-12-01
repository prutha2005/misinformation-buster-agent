import streamlit as st
import time
import re
import json
# Import logic from your working agents file
from agents import researcher_agent, fact_checker_agent, MODEL_NAME

# --- 1. PAGE CONFIGURATION ---
st.set_page_config(
    page_title="FactCheck AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. CUSTOM CSS ---
st.markdown("""
    <style>
    .main { background-color: #0E1117; color: #FAFAFA; }
    .stChatInput { border-radius: 20px; }
    
    /* Verdict Box */
    .verdict-box {
        padding: 20px;
        border-radius: 10px;
        background-color: #262730;
        border: 1px solid #4F4F4F;
        margin-bottom: 20px;
    }
    
    /* Source Cards */
    .source-card {
        padding: 10px;
        background-color: #1E1E1E;
        border: 1px solid #333;
        border-radius: 8px;
        margin-bottom: 10px;
        font-size: 0.9em;
    }
    .source-card a { color: #4DA6FF; text-decoration: none; }
    .source-card a:hover { text-decoration: underline; }
    
    h1 {
        background: -webkit-linear-gradient(45deg, #FF4B4B, #FF914D);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    </style>
    """, unsafe_allow_html=True)

# --- 3. HELPER FUNCTIONS ---
def extract_score(text):
    """Finds the number inside '**Truth Score:** 85/100'"""
    try:
        match = re.search(r"Truth Score:.*?(\d+)", text)
        if match: return int(match.group(1))
    except: return 0
    return 0

def parse_sources(evidence_text):
    """
    Crude parser to extract URLs and Titles from the raw evidence text
    to display them as nice cards.
    """
    sources = []
    # Split by "SOURCE:" blocks
    blocks = evidence_text.split("SOURCE:")
    for block in blocks:
        if "URL:" in block:
            try:
                lines = block.strip().split("\n")
                title = lines[0].strip()
                url_line = [l for l in lines if "URL:" in l][0]
                url = url_line.replace("URL:", "").strip()
                sources.append({"title": title, "url": url})
            except:
                continue
    return sources

# --- 4. SIDEBAR ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2620/2620573.png", width=80)
    st.title("FactCheck AI")
    
    st.markdown("### ⚙️ Settings")
    dev_mode = st.toggle("👨‍💻 Developer Mode", value=False, help="Show raw agent reasoning and JSON data.")
    
    st.markdown("---")
    st.success(f"⚡ Connected: `{MODEL_NAME}`")
    
    with st.expander("ℹ️ How it works"):
        st.markdown("""
        1. **Agent 1 (Researcher)**: Scans DuckDuckGo.
        2. **Agent 2 (Judge)**: Cross-references data.
        3. **Truth Meter**: Visualizes confidence.
        """)
    
    st.caption("Google AI Agents Capstone 2025")

# --- 5. MAIN UI ---
st.title("🕵️ The Misinformation Buster")
st.markdown("### *Don't get fooled. Verify with AI Agents.*")

# Initialize History
if "history" not in st.session_state:
    st.session_state.history = []

# Display History
for msg in st.session_state.history:
    if msg["role"] == "user":
        st.chat_message("user").write(msg["content"])
    else:
        with st.chat_message("assistant"):
            st.markdown(msg["content"])

# --- 6. AGENT WORKFLOW ---
claim = st.chat_input("Enter a rumor, headline, or claim to verify...")

if claim:
    st.chat_message("user").write(claim)
    st.session_state.history.append({"role": "user", "content": claim})

    result_container = st.chat_message("assistant")
    
    with result_container:
        # --- PHASE 1: RESEARCH ---
        status = st.status("🕵️ Agent 1 is investigating...", expanded=True)
        
        status.write("🧠 Analyzing claim semantics...")
        time.sleep(0.5)
        
        query, evidence = researcher_agent(claim)
        
        status.write(f"🔍 **Generated Search Query:** *'{query}'*")
        status.write("🌐 Fetching live web data...")
        
        if dev_mode:
            with st.expander("💾 [DEV] Raw Evidence Data"):
                st.code(evidence)

        # --- PHASE 2: JUDGMENT ---
        status.update(label="⚖️ Agent 2 is deliberating...", state="running")
        
        final_verdict = fact_checker_agent(claim, evidence)
        
        status.update(label="✅ Verification Complete", state="complete", expanded=False)

        # --- PHASE 3: VISUALIZATION ---
        score = extract_score(final_verdict)
        
        # 3a. The Meter
        if score > 70:
            badge_color = ":green[TRUSTWORTHY]"
            bar_color = "green"
        elif score < 40:
            badge_color = ":red[MISINFORMATION]"
            bar_color = "red"
        else:
            badge_color = ":orange[MIXED / UNVERIFIED]"
            bar_color = "orange"

        st.markdown(f"### Verdict: {badge_color}")
        st.progress(score / 100, text=f"Truth Confidence: {score}%")
        
        # 3b. The Verdict Text
        st.markdown(f'<div class="verdict-box">{final_verdict}</div>', unsafe_allow_html=True)

        # 3c. Source Cards (New!)
        st.markdown("#### 📚 Referenced Sources")
        sources = parse_sources(evidence)
        if sources:
            cols = st.columns(3)
            for i, src in enumerate(sources[:3]): # Show top 3
                with cols[i]:
                    st.markdown(f"""
                    <div class="source-card">
                        <b>{src['title'][:40]}...</b><br>
                        <a href="{src['url']}" target="_blank">🔗 Open Link</a>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.caption("No specific web sources could be parsed.")

        # 3d. Developer Observability (New!)
        if dev_mode:
            st.info("👨‍💻 **Developer Metrics**")
            st.json({
                "model_used": MODEL_NAME,
                "query_generated": query,
                "evidence_length": len(evidence),
                "response_length": len(final_verdict)
            })

        # Save to history (clean text only)
        st.session_state.history.append({"role": "assistant", "content": final_verdict})