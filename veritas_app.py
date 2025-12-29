import streamlit as st
from textblob import TextBlob
from newspaper import Article
from transformers import pipeline
import plotly.graph_objects as go
import time

# --- CONFIGURATION ---
st.set_page_config(page_title="Veritas 2.0 | Neural Integrity Engine", page_icon="👁️", layout="wide")

# Custom CSS for the "Cyber-Security" aesthetic
st.markdown("""
    <style>
    .stApp { background-color: #000000; color: #00ff41; font-family: 'Courier New', monospace; }
    .stTextInput>div>div>input { background-color: #111; color: #00ff41; border: 1px solid #333; }
    .highlight { background-color: #ff4b4b; color: white; padding: 2px 6px; border-radius: 2px; }
    .summary-box { border-left: 3px solid #00ff41; padding-left: 15px; background-color: #0a0a0a; }
    </style>
    """, unsafe_allow_html=True)

# --- NEURAL BRAIN (CACHED) ---
@st.cache_resource
def load_models():
    # 1. Summarizer Brain (DistilBART is fast and light)
    summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")
    
    # 2. Topic Classifier Brain (Zero-Shot)
    classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
    return summarizer, classifier

try:
    with st.spinner("🧠 Booting Neural Networks... (This runs once)"):
        summarizer_bot, classifier_bot = load_models()
except Exception as e:
    st.error(f"Error loading AI Models: {e}")

# --- LOGIC ENGINE ---
class VeritasEngine:
    def __init__(self):
        self.trigger_words = [
            "crisis", "catastrophe", "destroyed", "obliterated", "hates", 
            "worst", "disastrous", "shocking", "demand", "clash", "nightmare",
            "furious", "attack", "scandal", "absolute", "undeniably"
        ]

    def analyze_sentiment(self, text):
        blob = TextBlob(text)
        # Weigh subjective words heavily for manipulation score
        score = (blob.sentiment.subjectivity * 60) + (abs(blob.sentiment.polarity) * 20)
        
        # Add points for trigger words
        triggers = [w for w in text.split() if w.lower().strip(".,!?") in self.trigger_words]
        score += len(triggers) * 5
        
        return min(100, score), triggers

# --- UI COMPONENTS ---
def draw_gauge(score):
    color = "#00ff41" if score < 40 else "#ffbd45" if score < 70 else "#ff4b4b"
    fig = go.Figure(go.Indicator(
        mode = "gauge+number", value = score,
        title = {'text': "MANIPULATION INDEX", 'font': {'color': 'white'}},
        gauge = {
            'axis': {'range': [None, 100], 'tickcolor': "white"},
            'bar': {'color': color},
            'bgcolor': "rgba(0,0,0,0)",
            'bordercolor': "#333",
        }))
    fig.update_layout(paper_bgcolor = "rgba(0,0,0,0)", height=250)
    st.plotly_chart(fig, use_container_width=True)

def draw_sidebar():
    with st.sidebar:
        st.header("🧠 About Veritas")
        st.markdown("""
        **Veritas is a 'Spam Filter for Logic'.**
        
        It scans news articles for emotional manipulation, subjectivity, and clickbait tactics.
        """)
        
        st.divider()
        
        st.subheader("📖 How to use")
        st.markdown("""
        1. **Paste a URL** from any news site (CNN, Fox, BBC, etc.).
        2. Click **"INITIATE SCAN"**.
        3. Wait for the Neural Brain to read the text.
        """)
        
        st.divider()
        
        st.subheader("🎨 Understanding the Colors")
        st.markdown("""
        - 🟢 **LOW RISK (0-40):** Factual, balanced reporting.
        - 🟡 **MEDIUM RISK (40-70):** Contains opinion or some bias.
        - 🔴 **HIGH RISK (70+):** Highly emotional; trying to manipulate you.
        """)
        
        st.info("Built with Python, Transformers & Streamlit.")

# --- MAIN APP ---
def main():
    # Activate the Sidebar
    draw_sidebar()

    st.title("👁️ VERITAS 2.0")
    st.caption("NEURAL INTEGRITY & BIAS DETECTION SYSTEM")

    col1, col2 = st.columns([3, 1])
    with col1:
        url = st.text_input("ENTER TARGET URL:", placeholder="https://...")
    
    if st.button("INITIATE SCAN"):
        if not url: 
            st.warning("⚠️ Please enter a URL first.")
            return

        status = st.empty()
        status.info("🕷️ Deploying Spiders...")
        
        try:
            # 1. Scrape
            article = Article(url)
            article.download()
            article.parse()
            
            # 2. Analyze (Math)
            engine = VeritasEngine()
            manipulation_score, triggers = engine.analyze_sentiment(article.text)
            
            # 3. AI Classify (Topic)
            status.info("🤖 Classifying Topic...")
            topic_labels = ["Politics", "Disaster/Tragedy", "Finance", "Technology", "Entertainment"]
            topic_result = classifier_bot(article.text[:1000], topic_labels) # Check first 1000 chars
            top_topic = topic_result['labels'][0]
            
            # 4. AI Summarize
            status.info("🧠 Generating Neural Summary...")
            # Limit text to 3000 chars for speed, request concise summary
            summary = summarizer_bot(article.text[:3000], max_length=130, min_length=30, do_sample=False)
            summary_text = summary[0]['summary_text']
            
            status.empty() # Clear loading status

            # --- DISPLAY RESULTS ---
            st.divider()
            
            # Top Bar: Topic & Verdict
            m_col1, m_col2, m_col3 = st.columns(3)
            with m_col1:
                st.metric("DETECTED TOPIC", top_topic.upper())
            with m_col2:
                word_count = len(article.text.split())
                st.metric("WORD COUNT", word_count)
            with m_col3:
                risk_level = "LOW" if manipulation_score < 40 else "HIGH" if manipulation_score > 70 else "MEDIUM"
                st.metric("THREAT LEVEL", risk_level)

            # Middle: Gauge & Summary
            c1, c2 = st.columns([1, 2])
            with c1:
                draw_gauge(manipulation_score)
            with c2:
                st.subheader("NEURAL SUMMARY")
                st.markdown(f"<div class='summary-box'>{summary_text}</div>", unsafe_allow_html=True)

            # Bottom: Highlights
            st.divider()
            with st.expander("🔍 VIEW MANIPULATION TRIGGERS", expanded=False):
                highlighted_text = article.text
                for word in triggers:
                    highlighted_text = highlighted_text.replace(word, f"<span class='highlight'>{word}</span>")
                st.markdown(highlighted_text, unsafe_allow_html=True)

        except Exception as e:
            st.error(f"SCAN FAILED: {e}")

if __name__ == "__main__":
    main()