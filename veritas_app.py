import streamlit as st
from textblob import TextBlob
from newspaper import Article
import plotly.graph_objects as go
import nltk
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer

# --- SETUP & CONFIG ---
st.set_page_config(page_title="Veritas | Integrity Engine", page_icon="🛡️", layout="wide")

# --- NLTK FIX ---
# We download both 'punkt' and 'punkt_tab' to satisfy the new NLTK requirements
try:
    nltk.download('punkt')
    nltk.download('punkt_tab')
except Exception:
    pass
# ----------------

# Custom CSS
st.markdown("""
    <style>
    .stApp { background-color: #000000; color: #00ff41; font-family: 'Courier New', monospace; }
    .stTextInput>div>div>input { background-color: #111; color: #00ff41; border: 1px solid #333; }
    .highlight { background-color: #ff4b4b; color: white; padding: 2px 6px; border-radius: 2px; }
    .summary-box { border-left: 3px solid #00ff41; padding-left: 15px; background-color: #0a0a0a; }
    </style>
    """, unsafe_allow_html=True)

# --- LIGHTWEIGHT LOGIC ENGINE ---
class VeritasEngine:
    def __init__(self):
        self.trigger_words = [
            "crisis", "catastrophe", "destroyed", "obliterated", "hates", 
            "worst", "disastrous", "shocking", "demand", "clash", "nightmare",
            "furious", "attack", "scandal", "absolute", "undeniably"
        ]

    def analyze(self, text):
        blob = TextBlob(text)
        # 1. Subjectivity & Polarity
        subjectivity = blob.sentiment.subjectivity * 100
        polarity = blob.sentiment.polarity
        
        # 2. Trigger Word Search
        triggers = [w for w in text.split() if w.lower().strip(".,!?") in self.trigger_words]
        
        # 3. Calculate Score (0-100)
        # Base score on subjectivity
        score = subjectivity * 0.6 
        # Add points for extreme negativity
        if polarity < -0.2: score += 20
        # Add points for trigger words
        score += len(triggers) * 5
        
        return min(100, score), triggers

    def generate_summary(self, text, sentences_count=3):
        # LSA Summarization (Math-based, very fast, low memory)
        parser = PlaintextParser.from_string(text, Tokenizer("english"))
        summarizer = LsaSummarizer()
        summary = summarizer(parser.document, sentences_count)
        return " ".join([str(sentence) for sentence in summary])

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
        It scans news for emotional manipulation and clickbait tactics.
        """)
        st.divider()
        st.info("Running in Lite Mode (Optimized for Speed)")

# --- MAIN APP ---
def main():
    draw_sidebar()
    st.title("🛡️ VERITAS LITE")
    st.caption("INTEGRITY & BIAS DETECTION SYSTEM")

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
            
            # 2. Analyze
            engine = VeritasEngine()
            manipulation_score, triggers = engine.analyze(article.text)
            
            # 3. Summarize (The Lite Way)
            status.info("⚡ Generating Summary...")
            summary_text = engine.generate_summary(article.text)
            
            status.empty()

            # --- DISPLAY RESULTS ---
            st.divider()
            
            # Top Metrics
            m_col1, m_col2 = st.columns(2)
            with m_col1:
                st.metric("WORD COUNT", len(article.text.split()))
            with m_col2:
                risk_level = "LOW" if manipulation_score < 40 else "HIGH" if manipulation_score > 70 else "MEDIUM"
                st.metric("THREAT LEVEL", risk_level)

            # Gauge & Summary
            c1, c2 = st.columns([1, 2])
            with c1:
                draw_gauge(manipulation_score)
            with c2:
                st.subheader("CONTENT SUMMARY")
                st.markdown(f"<div class='summary-box'>{summary_text}</div>", unsafe_allow_html=True)

            # Highlights
            st.divider()
            with st.expander("🔍 VIEW TRIGGERS", expanded=False):
                highlighted_text = article.text
                for word in triggers:
                    highlighted_text = highlighted_text.replace(word, f"<span class='highlight'>{word}</span>")
                st.markdown(highlighted_text, unsafe_allow_html=True)

        except Exception as e:
            st.error(f"SCAN FAILED: {e}")

if __name__ == "__main__":
    main()