import json
import datetime
import os
import random
import re

import streamlit as st

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_DATASET_PATH = os.path.join(_SCRIPT_DIR, "MentalHealthChatbotDataset.json")

@st.cache_data
def load_mental_health_data():
    try:
        with open(_DATASET_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

EMOTION_KEYWORDS = {
    "anxious": ["anxious","anxiety","worry","worried","nervous","panic","fear","on edge","restless","scared","afraid","dread","uneasy","tense","phobia","terror"],
    "sad":     ["sad","depressed","depression","lonely","hopeless","cry","crying","grief","empty","down","blue","miserable","heartbroken","unhappy","sorrow","mourn","numb","lost"],
    "stressed":["stress","stressed","overwhelmed","pressure","burnout","exhausted","overworked","tense","deadline","too much","can't cope","falling apart","frantic","chaotic"],
    "angry":   ["angry","anger","furious","irritated","annoyed","frustrated","rage","mad","upset","bitter","resentful","hostile"],
    "happy":   ["happy","joy","great","excited","grateful","wonderful","blessed","cheerful","good","amazing","fantastic","positive","content","calm","peaceful","relaxed","better"],
}
MOOD_STRESS = {"anxious":74,"sad":58,"stressed":85,"angry":78,"happy":15,"neutral":40}
MOOD_COLORS = {"anxious":"#7c3aed","sad":"#0284c7","stressed":"#dc2626","angry":"#ea580c","happy":"#059669","neutral":"#64748b"}
MOOD_ICON   = {"anxious":"😰","sad":"😢","stressed":"😤","angry":"😠","happy":"😊","neutral":"😐"}

def detect_emotion(text):
    lowered = text.lower()
    scores = {m: 0 for m in EMOTION_KEYWORDS}
    for mood, words in EMOTION_KEYWORDS.items():
        for w in words:
            if w in lowered:
                scores[mood] += 1
    best = max(scores, key=scores.get)
    return "neutral" if scores[best] == 0 else best

def find_dataset_match(user_input, dataset):
    if not dataset:
        return None
    user_lower = user_input.lower()
    if isinstance(dataset, dict):
        best_score, best_val = 0, None
        for key, val in dataset.items():
            key_lower = str(key).lower()
            overlap = len(set(re.findall(r'\w+', key_lower)) & set(re.findall(r'\w+', user_lower)))
            if key_lower in user_lower or user_lower in key_lower:
                overlap += 3
            if overlap > best_score:
                best_score, best_val = overlap, val
        if best_score >= 2 and best_val:
            return (best_val if isinstance(best_val, str) else str(best_val)).strip()
        return None
    if isinstance(dataset, list):
        candidates = []
        for item in dataset:
            if isinstance(item, dict):
                q_keys = [k for k in item if k.lower() in ("question","input","q","prompt","context","text","pattern")]
                a_keys = [k for k in item if k.lower() in ("answer","output","a","response","reply","completion","resolution")]
                if not q_keys or not a_keys:
                    continue
                q_text = str(item[q_keys[0]]).lower()
                score = len(set(re.findall(r'\w+', q_text)) & set(re.findall(r'\w+', user_lower)))
                if q_text in user_lower or user_lower in q_text:
                    score += 5
                candidates.append((score, str(item[a_keys[0]])))
            elif isinstance(item, str):
                score = len(set(re.findall(r'\w+', item.lower())) & set(re.findall(r'\w+', user_lower)))
                candidates.append((score, item))
        if candidates:
            best = max(candidates, key=lambda x: x[0])
            if best[0] >= 2:
                return best[1].strip()
    return None

BASE_RESPONSES = {
    "anxious": [
        "What you're feeling is real, and it makes sense. Anxiety often spikes when things feel uncertain or out of control. Try naming five things you can see right now — it gently pulls the mind back to the present.",
        "You're not in danger, even when it feels that way. One grounding technique: press your feet flat on the floor, feel the weight, and take three slow breaths. You've handled hard moments before — this one will pass too.",
    ],
    "sad": [
        "Sadness deserves space, not rushing through. You don't have to fix how you feel right now. Reach out to someone you trust, even just to say 'I'm having a tough day.' Connection lifts the weight a little.",
        "Feeling low is part of being human, not a flaw. Be gentle with yourself today. Step outside for a few minutes — natural light and movement genuinely shift mood over time.",
    ],
    "stressed": [
        "When everything piles up, the mind can't think clearly. Try this: write down every task weighing on you, then circle just one to start. Breaking the overwhelm into one action creates momentum.",
        "You're carrying a lot. Stress builds when we feel no control — reclaim a small piece: close unnecessary tabs, take a 5-minute walk, drink a glass of water.",
    ],
    "angry": [
        "Anger is information — it's telling you something feels unfair. Before acting, give yourself a few minutes: step away, breathe, let the heat drop. Often there's hurt underneath the anger.",
        "Feeling angry is valid. Physical movement — even a brisk walk — metabolizes the adrenaline quickly. Once calmer, you'll see the situation with more clarity.",
    ],
    "happy": [
        "It's genuinely good to hear you're in a positive space. Savoring the moment — really noticing what's contributing to it — helps anchor that feeling.",
        "Hold onto this. Consciously appreciating good moments builds emotional resilience over time. Is there one person you could share this energy with today?",
    ],
    "neutral": [
        "Thanks for checking in. Sometimes 'just okay' is exactly where we are, and that's fine. Feel free to share more and we can look at it together.",
        "A calm, steady baseline is a good place to be. A short walk or doing one thing you've been putting off can shift the tone of the whole day.",
    ],
}

def analyze_and_respond(user_input):
    dataset = load_mental_health_data()
    mood = detect_emotion(user_input)
    st.session_state.mood = mood
    dataset_reply = find_dataset_match(user_input, dataset)
    base = random.choice(BASE_RESPONSES.get(mood, BASE_RESPONSES["neutral"]))
    if dataset_reply and len(dataset_reply) > 20:
        return f"{base}\n\n---\n\n**From the wellness library:** {dataset_reply}"
    return base

def stress_for_mood(mood):
    return MOOD_STRESS.get(mood, MOOD_STRESS["neutral"])

def go_to(target):
    st.session_state.prev_page = st.session_state.page
    st.session_state.page = target
    st.rerun()

# ── Page config ──
st.set_page_config(
    page_title="Mental Wellness",
    page_icon="🧘",
    layout="wide",
    initial_sidebar_state="expanded",   
)
st.markdown("""
    <style>
        [data-testid="collapsedControl"] {
            display: none !important;
        }
    button[data-testid="collapsedControl"] {
         background-color: #ffffff !important;  /* change from transparent */
}
     button[data-testid="collapsedControl"] svg {
       fill: #6366f1 !important;
}
    </style>
""", unsafe_allow_html=True)

# ── Session state ──
for k, v in [("mood","neutral"),("page","Home"),("prev_page",None),("breathing_started",False)]:
    if k not in st.session_state:
        st.session_state[k] = v
if "messages" not in st.session_state:
    st.session_state.messages = [{"role":"assistant","text":"Hello! I'm here to listen and support you. How are you feeling today?","time":datetime.datetime.now().strftime("%H:%M")}]

accent = MOOD_COLORS.get(st.session_state.mood, "#6366f1")

# ── CSS ── (aggressive overrides for sidebar + cards)
st.markdown(f"""
<style>
/* ===== RESET & BASE ===== */
/* FORCE LIGHT THEME */
.stApp {{
    background-color: #f8fafc !important;
    color: #0f172a !important;
}}

/* FIX ALL CARDS */
.fc, .card, .insight, [data-testid="metric-container"] {{
    background-color: #ffffff !important;
    color: #0f172a !important;
}}
.main .block-container {{
    padding-top: 1.75rem !important;
    padding-bottom: 3rem !important;
    max-width: 1060px !important;
}}

/* ===== SIDEBAR — force white background & dark text ===== */
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div,
section[data-testid="stSidebar"] > div:first-child {{
    background-color: #ffffff !important;
    background: #ffffff !important;
}}
section[data-testid="stSidebar"] *:not(button) {{
    color: #0f172a !important;
}}
section[data-testid="stSidebar"] {{
    border-right: 1px solid #e2e8f0 !important;
    box-shadow: 2px 0 12px rgba(0,0,0,0.06) !important;
}}

/* Sidebar nav buttons */
section[data-testid="stSidebar"] .stButton > button {{
    width: 100% !important;
    text-align: left !important;
    background: transparent !important;
    border: none !important;
    border-radius: 9px !important;
    padding: 0.5rem 0.75rem !important;
    font-size: 0.95rem !important;
    font-weight: 500 !important;
    color: #334155 !important;
    box-shadow: none !important;
    transition: background 0.15s !important;
}}
section[data-testid="stSidebar"] .stButton > button:hover {{
    background: #f1f5f9 !important;
    color: #4f46e5 !important;
    transform: none !important;
    box-shadow: none !important;
}}
/* GLOBAL BUTTON FIX (EXCEPT SIDEBAR) */
.stButton > button {{
    background-color: #6366f1 !important;
    color: white !important;
    border: none !important;
}}

/* HOVER */
.stButton > button:hover {{
    background-color: #4f46e5 !important;
}}

/* 🔥 PROTECT SIDEBAR (VERY IMPORTANT) */
section[data-testid="stSidebar"] .stButton > button {{
    background: transparent !important;
    color: #334155 !important;
}}
/* 🔥 FORCE SIDEBAR FIX */
section[data-testid="stSidebar"] {{
            
    display: block !important;
    visibility: visible !important;
    opacity: 1 !important;
    width: 260px !important;
}}

section[data-testid="stSidebar"] > div {{
    display: block !important;
}}
/* ===== MAIN AREA BUTTONS ===== */
.stButton > button {{
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 0.93rem !important;
    padding: 0.55rem 1.1rem !important;
    transition: all 0.15s ease !important;
}}
button[data-testid="baseButton-primary"] {{
    background: #6366f1 !important;
    color: #ffffff !important;
    border: none !important;
    box-shadow: 0 2px 12px rgba(99,102,241,0.3) !important;
}}
button[data-testid="baseButton-primary"]:hover {{
    background: #4f46e5 !important;
    transform: translateY(-1px) !important;
}}
button[data-testid="baseButton-secondary"] {{
    background: #ffffff !important;
    color: #475569 !important;
    border: 1.5px solid #e2e8f0 !important;
}}
button[data-testid="baseButton-secondary"]:hover {{
    background: #f8fafc !important;
    transform: translateY(-1px) !important;
}}

/* ===== BACK BUTTON ===== */
.back-btn button {{
    background: transparent !important;
    border: none !important;
    color: #6366f1 !important;
    font-size: 0.92rem !important;
    font-weight: 600 !important;
    padding: 0.25rem 0.5rem !important;
    box-shadow: none !important;
}}
.back-btn button:hover {{
    background: #eef2ff !important;
    transform: none !important;
    box-shadow: none !important;
}}

/* ===== FEATURE CARDS (HOME PAGE) ===== */
.fc {{
    background: #ffffff !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 16px !important;
    padding: 1.35rem 1.25rem !important;
    box-shadow: 0 2px 12px rgba(15,23,42,0.05) !important;
    transition: box-shadow 0.2s, transform 0.2s !important;
    margin-bottom: 0.5rem !important;
    color: #0f172a !important;   /* 🔥 ensures no dark/black text issues */
}}
.fc:hover {{
    box-shadow: 0 8px 28px rgba(99,102,241,0.14) !important;
    transform: translateY(-2px) !important;
    border-color: #c7d2fe !important;
}}
.fc .fc-icon {{ font-size: 1.75rem; margin-bottom: 0.6rem; display: block; }}
.fc .fc-title {{
    font-size: 1rem !important;
    font-weight: 700 !important;
    color: #0f172a !important;
    margin: 0 0 0.35rem 0 !important;
    display: block !important;
}}
.fc .fc-desc {{
    font-size: 0.86rem !important;
    color: #64748b !important;
    line-height: 1.55 !important;
    display: block !important;
}}

/* Card "open" button — styled as small ghost link */
.card-open-btn button {{
    background: transparent !important;
    border: none !important;
    color: #6366f1 !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    padding: 0.2rem 0 !important;
    box-shadow: none !important;
    text-decoration: underline !important;
    width: auto !important;
}}
.card-open-btn button:hover {{
    color: #4f46e5 !important;
    background: transparent !important;
    transform: none !important;
    box-shadow: none !important;
}}

/* ===== TEXT INPUT ===== */
.stTextInput input {{
    border-radius: 12px !important;
    border: 1.5px solid #e2e8f0 !important;
    padding: 0.65rem 1rem !important;
    font-size: 0.95rem !important;
    background: #ffffff !important;
    color: #0f172a !important;
}}
.stTextInput input:focus {{
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.15) !important;
}}
.stTextInput input::placeholder {{ color: #94a3b8 !important; }}

/* ===== METRICS ===== */
[data-testid="stMetricValue"] {{ color: #0f172a !important; font-weight: 700 !important; }}
[data-testid="stMetricLabel"] {{ color: #64748b !important; font-size: 0.85rem !important; }}
[data-testid="metric-container"] {{
    background: #ffffff !important;
    border: 1px solid #f1f5f9 !important;
    border-radius: 14px !important;
    padding: 1rem 1.2rem !important;
    box-shadow: 0 2px 12px rgba(15,23,42,0.04) !important;
}}

/* ===== HERO ===== */
.hero {{
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
    border-radius: 20px; padding: 2rem 2.25rem;
    box-shadow: 0 16px 48px rgba(99,102,241,0.28);
    color: #fff; margin-bottom: 1.5rem;
}}
.hero h1 {{ font-size: 1.85rem; font-weight: 700; margin: 0 0 0.5rem 0; color: #fff !important; }}
.hero p  {{ color: rgba(255,255,255,0.9); font-size: 1rem; line-height: 1.6; margin: 0; }}

/* ===== CHAT ===== */
.chat-wrap {{ max-width: 700px; margin: 0 auto; display: flex; flex-direction: column; }}
.msg-row {{ display: flex; align-items: flex-end; gap: 10px; margin: 6px 0; }}
.msg-row.user {{ flex-direction: row-reverse; }}
.avatar {{ width: 34px; height: 34px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1rem; flex-shrink: 0; }}
.avatar.ai  {{ background: #eef2ff; }}
.avatar.usr {{ background: #6366f1; color: #fff; }}
.bubble {{ max-width: 78%; padding: 11px 15px; border-radius: 18px; font-size: 0.94rem; line-height: 1.55; }}
.bubble.ai {{
    background-color: #f1f5f9 !important;
    color: #1e293b !important;
}}

.bubble.usr {{
    background-color: #6366f1 !important;
    color: #ffffff !important;
}}
.bubble hr  {{ border-color: #cbd5e1; margin: 8px 0; }}
.ts {{ font-size: 0.72rem; color: #94a3b8; margin-top: 4px; padding: 0 4px; align-self: flex-end; }}
.msg-row.user .ts {{ text-align: right; }}

/* ===== MOOD PILL ===== */
.mood-pill {{
    display: inline-flex; align-items: center; gap: 5px;
    padding: 0.3rem 0.8rem; border-radius: 999px;
    background: {accent}22; color: {accent};
    font-weight: 600; border: 1.5px solid {accent}55; font-size: 0.88rem;
}}

/* ===== BREATHING ===== */
.breath-panel {{ background: linear-gradient(160deg,#f0fdfa,#f5f3ff); border: 1px solid #e9d5ff; border-radius: 20px; padding: 1.25rem; }}
.breath-shell {{ display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 300px; padding: 1.5rem; }}
.breath-circle {{ width: 160px; height: 160px; border-radius: 50%; background: radial-gradient(circle at 32% 32%, #818cf8, #6366f1); box-shadow: 0 0 60px rgba(99,102,241,0.4); animation: bc 12s ease-in-out infinite; }}
@keyframes bc {{ 0%{{transform:scale(0.85);opacity:.9}} 32%{{transform:scale(1.22);opacity:1}} 48%{{transform:scale(1.22);opacity:1}} 80%{{transform:scale(0.85);opacity:.9}} 100%{{transform:scale(0.85);opacity:.9}} }}
.phase-row {{ margin-top: 1.2rem; text-align: center; font-size: 1.1rem; font-weight: 700; color: #4f46e5; }}
.phase-inhale {{ animation: pi 12s ease-in-out infinite; opacity: 0; }}
.phase-hold   {{ animation: ph 12s ease-in-out infinite; opacity: 0; }}
.phase-exhale {{ animation: pe 12s ease-in-out infinite; opacity: 0; }}
@keyframes pi {{ 0%,3%{{opacity:1}} 34%,100%{{opacity:0}} }}
@keyframes ph {{ 0%,33%{{opacity:0}} 34%,48%{{opacity:1}} 49%,100%{{opacity:0}} }}
@keyframes pe {{ 0%,48%{{opacity:0}} 49%,78%{{opacity:1}} 79%,100%{{opacity:0}} }}

/* ===== SUGGESTIONS ===== */
.sb {{ border-left: 3px solid {accent}; padding: 0.85rem 1.1rem; margin: 0.65rem 0; background: #ffffff; border-radius: 0 14px 14px 0; box-shadow: 0 2px 10px rgba(15,23,42,0.04); }}
.sb p {{ color: #334155; margin: 0; font-size: 0.94rem; line-height: 1.55; }}

/* ===== INSIGHT ===== */
.insight {{ background: #ffffff; border-radius: 16px; border-left: 4px solid {accent}; padding: 1.2rem 1.5rem; box-shadow: 0 2px 12px rgba(15,23,42,0.05); }}
.insight p {{ color: #475569; line-height: 1.6; margin: 0; font-size: 0.95rem; }}

/* ===== CARD (generic) ===== */
.card {{ background: #ffffff; border: 1px solid #f1f5f9; border-radius: 16px; padding: 1.25rem 1.5rem; box-shadow: 0 2px 16px rgba(15,23,42,0.05); }}

/* ===== HIDE STREAMLIT CHROME ===== */
#MainMenu {{visibility: hidden;}}
footer {{visibility: hidden;}}
/* REMOVE TOP BLACK HEADER COMPLETELY */
header {{
    background: transparent !important;
    height: 0px !important;
}}
.stAlert {{ border-radius: 12px !important; }}
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════
with st.sidebar:
    st.markdown("""
        <div style="padding:0.5rem 0 1rem 0;">
            <div style="font-size:1.5rem;">🧘</div>
            <div style="font-size:1.05rem;font-weight:700;color:#0f172a;margin-top:4px;">Mental Wellness</div>
            <div style="font-size:0.8rem;color:#94a3b8;margin-top:2px;">Runs locally · no external APIs</div>
        </div>
        <div style="font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.07em;color:#94a3b8;margin-bottom:0.5rem;">Navigation</div>
    """, unsafe_allow_html=True)

    nav_pages = [("🏠", "Home"), ("💬", "Chat"), ("📊", "Mood Dashboard"), ("🌬️", "Breathing"), ("✨", "Suggestions")]
    for icon, label in nav_pages:
        if st.button(f"{icon}  {label}", key=f"nav_{label}"):
            go_to(label)

    st.markdown("<hr style='border-color:#e2e8f0;margin:1rem 0;'>", unsafe_allow_html=True)
    mood_now = st.session_state.mood
    st.markdown(f"""
        <div style="font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.07em;color:#94a3b8;margin-bottom:0.5rem;">Current Mood</div>
        <span class="mood-pill">{MOOD_ICON.get(mood_now,'')} {mood_now.title()}</span>
        <div style="font-size:0.78rem;color:#94a3b8;margin-top:0.5rem;">Detected from your last message</div>
    """, unsafe_allow_html=True)

page = st.session_state.page

# ── BACK BUTTON ──
if page != "Home":
    back_target = st.session_state.prev_page if st.session_state.prev_page else "Home"
    back_label  = f"← Back to {back_target}"
    st.markdown('<div class="back-btn">', unsafe_allow_html=True)
    if st.button(back_label, key="back_btn"):
        st.session_state.page = back_target
        st.session_state.prev_page = None
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# HOME
# ═══════════════════════════════════════════
if page == "Home":
    st.markdown("""
        <div class="hero">
            <h1>Your Mental Wellness Space</h1>
            <p>A calm, private space to check in with how you feel, breathe through stress,
               and find gentle guidance — all within your browser session.</p>
        </div>
    """, unsafe_allow_html=True)

    m = st.session_state.mood
    ca, cb, cc = st.columns(3)
    with ca: st.metric("Current Mood", f"{MOOD_ICON.get(m,'')} {m.title()}")
    with cb: st.metric("Stress Index", f"{stress_for_mood(m)} / 100")
    with cc:
        focus_map = {"anxious":"Breath & Grounding","stressed":"Pause & Reset","sad":"Warmth & Movement","angry":"Release & Reflect","happy":"Savour & Share"}
        st.metric("Today's Focus", focus_map.get(m, "Check In Gently"))

    st.markdown("<div style='height:1.25rem'></div>", unsafe_allow_html=True)

    tiles = [
        ("💬", "Chat",        "Talk through how you're feeling for instant mood detection and tailored support.", "Chat"),
        ("📊", "Dashboard",   "See your mood, stress level, and a sample wellbeing trend at a glance.",          "Mood Dashboard"),
        ("🌬️", "Breathe",    "A guided circle animation for box breathing whenever you need to slow down.",      "Breathing"),
        ("✨", "Suggestions", "Yoga poses, micro-breaks, and tips matched to your detected mood.",                "Suggestions"),
    ]

    c1, c2, c3, c4 = st.columns(4)
    for col, (icon, title, desc, target) in zip([c1, c2, c3, c4], tiles):
        with col:
            # White card HTML (no button — pure display)
            st.markdown(f"""
                <div class="fc">
                    <span class="fc-icon">{icon}</span>
                    <span class="fc-title">{title}</span>
                    <span class="fc-desc">{desc}</span>
                </div>
            """, unsafe_allow_html=True)
            # Clickable link button right below card
            st.markdown('<div class="card-open-btn">', unsafe_allow_html=True)
            if st.button(f"Open {title} →", key=f"open_{title}"):
                go_to(target)
            st.markdown("</div>", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# CHAT
# ═══════════════════════════════════════════
elif page == "Chat":
    st.markdown("""
        <div style="text-align:center;margin-bottom:1.5rem;">
            <h2 style="font-size:1.5rem;font-weight:700;color:#0f172a;margin:0 0 0.25rem 0;">Companion Chat</h2>
            <p style="color:#94a3b8;font-size:0.9rem;margin:0;">Share how you feel — your mood is detected privately on your device.</p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="chat-wrap">', unsafe_allow_html=True)
    for msg in st.session_state.messages:
        is_user    = msg["role"] == "user"
        row_cls    = "user" if is_user else ""
        bubble_cls = "usr"  if is_user else "ai"
        avatar_cls = "usr"  if is_user else "ai"
        avatar_icon= "🧑"   if is_user else "🧘"
        text_html  = msg["text"].replace("\n\n---\n\n","<hr>").replace("\n\n","<br><br>").replace("\n","<br>")
        st.markdown(f"""
            <div class="msg-row {row_cls}">
                <div class="avatar {avatar_cls}">{avatar_icon}</div>
                <div>
                    <div class="bubble {bubble_cls}">{text_html}</div>
                    <div class="ts">{msg["time"]}</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    user_input = st.text_input("msg", placeholder="Tell me how you're feeling…", key="chat_input", label_visibility="collapsed")
    col1, col2 = st.columns([5,1])
    with col1: send  = st.button("Send",  type="primary",   use_container_width=True)
    with col2: clear = st.button("Clear", type="secondary", use_container_width=True)

    if clear:
        st.session_state.messages = [{"role":"assistant","text":"Chat cleared. How are you feeling right now?","time":datetime.datetime.now().strftime("%H:%M")}]
        st.rerun()
    if send:
        if user_input.strip():
            ts = datetime.datetime.now().strftime("%H:%M")
            st.session_state.messages.append({"role":"user","text":user_input,"time":ts})
            response = analyze_and_respond(user_input)
            st.session_state.messages.append({"role":"assistant","text":response,"time":datetime.datetime.now().strftime("%H:%M")})
            st.rerun()
        else:
            st.warning("Please type something before sending.")

# ═══════════════════════════════════════════
# MOOD DASHBOARD
# ═══════════════════════════════════════════
elif page == "Mood Dashboard":
    st.markdown("<h2 style='font-size:1.5rem;font-weight:700;color:#0f172a;margin:0 0 0.15rem 0;'>Mood Dashboard</h2><p style='color:#94a3b8;font-size:0.88rem;margin:0 0 1.5rem 0;'>Reflects your latest chat message.</p>", unsafe_allow_html=True)

    mood = st.session_state.mood
    ca, cb, cc = st.columns(3)
    with ca: st.metric("Mood",         f"{MOOD_ICON.get(mood,'')} {mood.title()}")
    with cb: st.metric("Stress Level", f"{stress_for_mood(mood)} / 100")
    with cc:
        focus = {"anxious":"Breath & Grounding","stressed":"Pause & Reset","sad":"Warmth & Movement","angry":"Release & Reflect","happy":"Savor & Share"}.get(mood,"Check In Gently")
        st.metric("Focus", focus)

    st.markdown("<div style='height:0.75rem'></div>", unsafe_allow_html=True)
    insight_text = {
        "anxious": "Racing thoughts and physical tension are common signs of anxiety. Grounding — focusing on physical sensations — can interrupt the spiral.",
        "sad":     "Sadness often asks us to slow down and process something. Small acts of connection and self-care can gently shift the weight.",
        "stressed":"Stress narrows our thinking. Stepping back, even briefly, restores perspective and the ability to prioritize.",
        "angry":   "Anger signals something feels unjust or out of control. Movement and a short pause before responding makes a real difference.",
        "happy":   "Positive emotions broaden our thinking. Savoring this state helps build lasting emotional resilience.",
        "neutral": "A steady baseline is a good foundation. This is a great time to reflect on what you need today.",
    }
    st.markdown(f"""
        <div class="insight">
            <div style="font-weight:600;color:#0f172a;margin-bottom:0.5rem;">{MOOD_ICON.get(mood,'😐')} How you may be feeling</div>
            <p>{insight_text.get(mood, insight_text['neutral'])}</p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    st.markdown('<p style="color:#0f172a;font-weight:600;font-size:0.9rem;margin-bottom:0.5rem;">Wellbeing trend — sample week</p>', unsafe_allow_html=True)
    mood_score_map = {"happy":5,"neutral":3,"sad":2,"anxious":2,"stressed":2,"angry":1}
    trend = [random.randint(2,4) for _ in range(6)] + [mood_score_map.get(mood,3)]
    st.line_chart({"Wellbeing (1–5)": trend}, height=210)
    st.caption("Sample data for illustration · today's point reflects your detected mood.")

# ═══════════════════════════════════════════
# BREATHING
# ═══════════════════════════════════════════
elif page == "Breathing":
    st.markdown("<h2 style='font-size:1.5rem;font-weight:700;color:#0f172a;margin:0 0 0.15rem 0;'>Breathing Exercise</h2><p style='color:#94a3b8;font-size:0.88rem;margin:0 0 1.25rem 0;'>Follow the circle — expand with it to inhale, hold, then release as it softens.</p>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        if st.button("Start", type="primary", use_container_width=True):
            st.session_state.breathing_started = True
    with c2:
        if st.button("Reset", type="secondary", use_container_width=True):
            st.session_state.breathing_started = False
            st.rerun()

    if st.session_state.breathing_started:
        st.markdown("""
            <div class="breath-panel">
                <div class="breath-shell">
                    <div class="breath-circle"></div>
                    <div class="phase-row">
                        <span class="phase-inhale">Inhale · 4s</span>
                        <span class="phase-hold">Hold · 4s</span>
                        <span class="phase-exhale">Exhale · 4s</span>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    else:
        st.info("Press **Start** to begin the breathing animation.")

    st.markdown("""
        <div class="card" style="margin-top:1rem;">
            <div style="font-weight:600;color:#0f172a;margin-bottom:0.4rem;">💡 Tips for best effect</div>
            <p style="color:#475569;font-size:0.92rem;line-height:1.6;margin:0;">
                Sit tall with feet flat on the floor. Let your belly expand as you inhale —
                not just your chest. Even 3–4 cycles can lower your heart rate noticeably.
            </p>
        </div>
    """, unsafe_allow_html=True)

# ═══════════════════════════════════════════
# SUGGESTIONS
# ═══════════════════════════════════════════
elif page == "Suggestions":
    mood = st.session_state.mood
    st.markdown(f"""
        <h2 style="font-size:1.5rem;font-weight:700;color:#0f172a;margin:0 0 0.15rem 0;">Suggestions for you</h2>
        <p style="color:#94a3b8;font-size:0.88rem;margin:0 0 1.25rem 0;">
            Tailored to your current mood &nbsp;
            <span class="mood-pill">{MOOD_ICON.get(mood,'')} {mood.title()}</span>
        </p>
    """, unsafe_allow_html=True)

    content = {
        "anxious": ("Grounding & Calm", [
            ("🫁","Breathing","Box breathing: inhale 4 · hold 4 · exhale 4 · hold 4. Repeat four rounds."),
            ("🧘","Meditation","Body scan from your toes upward — name each sensation without judging it."),
            ("🌿","Yoga","Child's pose, legs-up-the-wall, and gentle seated forward fold."),
            ("☕","Small comfort","Wrap your hands around a warm drink and focus only on the warmth for 60 seconds."),
        ]),
        "sad": ("Warmth & Movement", [
            ("🎵","Music","Play a slow playlist you associate with comfort or a happier memory."),
            ("🚶","Short walk","Ten minutes outside — try to notice three colors and three sounds around you."),
            ("🧘","Yoga","Heart-openers: gentle cobra, cat-cow, and supported bridge pose."),
            ("📝","Journaling","Write one sentence about something — however small — that felt okay today."),
        ]),
        "stressed": ("Reset & Structure", [
            ("⏸️","Pomodoro break","25 min focused work, then 5 min completely away from your screen."),
            ("📋","Task simplify","Write only your next three actions. Hide or close everything else."),
            ("🧘","Yoga","Standing side stretch, seated spinal twist, and a brief downward dog."),
            ("💧","Hydrate","Drink a full glass of water. Dehydration amplifies the feeling of overwhelm."),
        ]),
        "angry": ("Release & Reflect", [
            ("🏃","Move it out","A brisk 10-min walk or some jumping jacks — physical movement metabolizes adrenaline fast."),
            ("✍️","Write it out","Dump every thought onto paper without filtering. You don't have to keep it."),
            ("🧘","Yoga","Cat-cow, wide-legged forward fold, and a long exhale twist."),
            ("⏳","Wait rule","Commit to not responding to anything that upset you for at least 20 minutes."),
        ]),
        "happy": ("Savor & Share", [
            ("✨","Gratitude","Write one win and one person you appreciate right now."),
            ("🌤️","Energize","Light stretch or a short dance to one song you love."),
            ("🧘","Yoga","Sun salutation A at an easy, joyful pace."),
            ("📤","Share it","Send a kind message to someone — spreading good energy amplifies it."),
        ]),
    }
    section_title, items = content.get(mood, ("Balance & Steadiness", [
        ("✨","Gratitude","Note one small thing that went well and appreciate it fully."),
        ("🌤️","Movement","A gentle stretch or a short walk to invite more energy in."),
        ("🧘","Yoga","Sun salutation A at an easy, relaxed pace."),
        ("💬","Connect","Reach out to someone you haven't spoken to in a while."),
    ]))

    st.markdown(f"### {section_title}")
    for icon, label, text in items:
        st.markdown(f'<div class="sb"><p><strong>{icon} {label}:</strong> {text}</p></div>', unsafe_allow_html=True)