from ai_engine import get_ai_response
from database import (
    create_conversation,
    save_message,
    get_conversations,
    get_messages,
    update_conversation_title,
    delete_conversation,
    clear_conversation,
    log_study_activity,
    get_study_activity_counts,
    save_quiz_history,
    complete_quiz_history,
    get_quiz_history,
    get_quiz_record,
    get_prior_quiz_questions,

)

import hashlib
import uuid
import streamlit as st
# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="AI Study Assistant",
    page_icon="🎓",
    layout="wide"
)

# ---------------- CSS ----------------

st.markdown(
    """
<style>
/* Soft entrance motion for Streamlit page reruns and navigation changes. */
@keyframes page-enter {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes message-enter {
    from { opacity: 0; transform: translateY(8px) scale(0.99); }
    to { opacity: 1; transform: translateY(0) scale(1); }
}

/* Keep the app frame still while the main content and sidebar scroll inside it. */
html, body, [data-testid="stAppViewContainer"] {
    height: 100%;
    overflow: hidden;
}

[data-testid="stAppViewContainer"] {
    height: 100vh;
}

[data-testid="stMain"] {
    height: 100vh;
    overflow-y: auto;
    overscroll-behavior-y: contain;
    scrollbar-gutter: stable;
}

[data-testid="stSidebar"] > div:first-child {
    height: 100vh;
    overflow-y: auto;
    overscroll-behavior-y: contain;
    scrollbar-gutter: stable;
}

.main .block-container {
    min-height: 100%;
    box-sizing: border-box;
}

/* FUTURISTIC CHAT INTERFACE */
[data-testid="stChatMessage"] {
    background: linear-gradient(135deg, #11101A, #17101D) !important;
    border: 1px solid #482044 !important;
    border-radius: 16px !important;
    padding: 18px !important;
    margin-bottom: 16px !important;
    transition: transform 220ms ease, border-color 220ms ease, box-shadow 220ms ease;
    animation: message-enter 360ms ease-out both;
}

[data-testid="stChatMessage"]:hover {
    transform: translateY(-2px);
    border-color: #70406A !important;
}

[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
    border-left: 3px solid #00D9FF !important;
    box-shadow: -4px 0 14px rgba(0, 217, 255, 0.08);
}

[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    border-left: 3px solid #FF236C !important;
    background: linear-gradient(120deg, #21101D, #17101A) !important;
    box-shadow: -4px 0 14px rgba(255, 35, 108, 0.08);
}

[data-testid="chatAvatarIcon-assistant"] {
    color: #00D9FF !important;
}

[data-testid="chatAvatarIcon-user"] {
    color: #FF4D91 !important;
}

[data-testid="stChatMessage"] p {
    color: #EEEEF5 !important;
    line-height: 1.7;
}

[data-testid="stChatInput"] {
    background: #100E18 !important;
    border: 1px solid #8C2864 !important;
    border-radius: 16px !important;
    box-shadow: 0 0 12px rgba(255, 35, 108, 0.08);
}

[data-testid="stChatInput"]:focus-within {
    border-color: #00D9FF !important;
    box-shadow: 0 0 15px rgba(0, 217, 255, 0.2);
}

[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: #17101D !important;
    border: 1px solid #8C2864 !important;
    border-radius: 10px !important;
}

[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #FF4D91 !important;
}

/* GLOBAL */
.stApp {
    background: #050505 !important;
    color: #FFFFFF !important;
}

.main .block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

header[data-testid="stHeader"] {
    background: #050505;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #100914, #080808) !important;
    border-right: 1px solid #B00055;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

h1, h2, h3, h4 {
    color: #FFFFFF !important;
}

/* HOME HERO */
.hero {
    background: linear-gradient(115deg, #17001F, #350019, #101B3D, #061F2A);
    border: 1px solid #FF236C;
    border-radius: 18px;
    padding: 32px;
    box-shadow:
        0 0 12px rgba(255, 35, 108, 0.2),
        0 0 25px rgba(0, 200, 255, 0.08);
    animation: page-enter 550ms cubic-bezier(0.2, 0.75, 0.25, 1) both;
}

.hero h1 {
    color: #FFFFFF !important;
    text-shadow: 0 0 12px rgba(255, 35, 108, 0.4);
}

.hero p {
    color: #D6D6E8 !important;
}

/* TOOL CARDS */
.tool-card {
    background: linear-gradient(145deg, #17121C, #0D0D12) !important;
    border: 1px solid #70204D;
    border-radius: 16px;
    padding: 23px;
    min-height: 155px;
    margin-bottom: 15px;
    transition: transform 240ms ease, border-color 240ms ease, box-shadow 240ms ease;
    animation: page-enter 480ms cubic-bezier(0.2, 0.75, 0.25, 1) both;
}

.tool-card:nth-child(2) { animation-delay: 70ms; }
.tool-card:nth-child(3) { animation-delay: 140ms; }

.tool-card:hover {
    transform: translateY(-5px);
    border-color: #00D9FF;
    box-shadow:
        0 0 12px rgba(0, 217, 255, 0.2),
        0 0 20px rgba(255, 35, 108, 0.12);
}

.tool-card h3 {
    color: #FF4D91 !important;
}

.tool-card p {
    color: #C4C4D0 !important;
}

/* BUTTONS */
.stButton > button {
    background: linear-gradient(100deg, #B00055, #E51E65) !important;
    color: white !important;
    border: 1px solid #FF72B6 !important;
    border-radius: 10px;
    font-weight: 600;
    transition: 0.25s ease;
    box-shadow: 0 0 8px rgba(255, 35, 108, 0.12);
}

.stButton > button:hover {
    background: linear-gradient(100deg, #E51E65, #7928CA) !important;
    border-color: #00E5FF !important;
    box-shadow: 0 0 16px rgba(0, 229, 255, 0.3);
    transform: translateY(-2px);
}

/* INPUTS */
.stTextInput input,
.stTextArea textarea,
.stChatInput textarea,
[data-baseweb="select"] > div {
    background: #15121B !important;
    color: white !important;
    border: 1px solid #8C2864 !important;
    border-radius: 10px !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus,
.stChatInput textarea:focus {
    border-color: #00D9FF !important;
    box-shadow: 0 0 10px rgba(0, 217, 255, 0.2);
}

/* METRICS */
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #19101E, #101018);
    border: 1px solid #8A245F;
    border-radius: 14px;
    padding: 17px;
    transition: transform 220ms ease, border-color 220ms ease, box-shadow 220ms ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    border-color: #00D9FF;
    box-shadow: 0 8px 24px rgba(0, 217, 255, 0.1);
}

[data-testid="stMetricValue"] {
    color: #00D9FF !important;
}

[data-testid="stMetricLabel"] {
    color: #D5B8E8 !important;
}

/* SIDEBAR RADIO */
[data-testid="stSidebar"] [role="radiogroup"] label {
    color: #FFFFFF !important;
}

/* PROGRESS */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #FF236C, #9D4EDD, #00D9FF) !important;
}

/* DIVIDERS, CAPTIONS, SCROLLBAR */
hr {
    border-color: #582347 !important;
}

.stCaption {
    color: #AAAAAA !important;
}

::-webkit-scrollbar {
    width: 7px;
}

::-webkit-scrollbar-track {
    background: #050505;
}

::-webkit-scrollbar-thumb {
    background: linear-gradient(#FF236C, #7928CA);
    border-radius: 10px;
}

/* Keep motion comfortable for people who request reduced animation. */
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        scroll-behavior: auto !important;
        transition-duration: 0.01ms !important;
    }
}

/* GENESIS-inspired dark navy and violet visual system. */
:root {
    --surface: #0b0d20;
    --surface-raised: #111530;
    --surface-border: rgba(131, 103, 255, 0.2);
    --accent: #8b5cf6;
    --accent-bright: #a78bfa;
    --text-muted: #a6accb;
}

.stApp {
    background:
        radial-gradient(ellipse at 78% 6%, rgba(62, 39, 150, 0.2), transparent 33%),
        radial-gradient(ellipse at 5% 80%, rgba(27, 62, 145, 0.12), transparent 35%),
        #070918 !important;
}

.main .block-container {
    max-width: 1480px;
    padding: 1.5rem clamp(1rem, 3vw, 2.75rem) 3rem;
}

header[data-testid="stHeader"] {
    background: rgba(7, 9, 24, 0.88);
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0c0e23 0%, #090a19 100%) !important;
    border-right: 1px solid rgba(139, 92, 246, 0.24) !important;
}

[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.65rem;
}

.brand-lockup {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 8px 4px 18px;
}

.brand-mark {
    display: grid;
    place-items: center;
    width: 42px;
    height: 42px;
    border: 1px solid rgba(167, 139, 250, 0.65);
    border-radius: 14px;
    color: #d7c7ff;
    font-size: 22px;
    background: radial-gradient(circle at 35% 25%, #5625bd, #171136 72%);
    box-shadow: 0 0 22px rgba(139, 92, 246, 0.35);
}

.brand-name {
    color: #f4f2ff;
    font-size: 15px;
    font-weight: 800;
    letter-spacing: 0.12em;
}

.brand-caption {
    color: #9da4c9;
    font-size: 11px;
    margin-top: 3px;
}

[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 6px;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    min-height: 42px;
    padding: 0 12px;
    border: 1px solid transparent;
    border-radius: 12px;
    color: #b3bad7 !important;
    transition: background 180ms ease, border-color 180ms ease, color 180ms ease;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(139, 92, 246, 0.1);
    color: #fff !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    color: #fff !important;
    background: linear-gradient(100deg, rgba(115, 60, 230, 0.42), rgba(66, 52, 159, 0.24));
    border-color: rgba(167, 139, 250, 0.34);
    box-shadow: inset 3px 0 #a78bfa, 0 6px 20px rgba(69, 42, 160, 0.14);
}

[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {
    display: none;
}

[data-testid="stSidebar"] [role="radiogroup"] label p {
    font-size: 13px;
    font-weight: 550;
}

[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #e7e2ff !important;
}

.hero {
    position: relative;
    display: flex;
    align-items: center;
    min-height: 215px;
    overflow: hidden;
    padding: clamp(24px, 4vw, 42px);
    border: 1px solid rgba(139, 92, 246, 0.4);
    border-radius: 24px;
    background:
        radial-gradient(circle at 82% 48%, rgba(81, 43, 195, 0.45), transparent 23%),
        linear-gradient(110deg, #171337 0%, #11142f 52%, #101a39 100%);
    box-shadow: 0 18px 55px rgba(3, 4, 18, 0.35), inset 0 1px rgba(255,255,255,.04);
}

.hero::after {
    content: "✦";
    position: absolute;
    right: 10%;
    top: 50%;
    display: grid;
    place-items: center;
    width: clamp(110px, 17vw, 190px);
    aspect-ratio: 1;
    border: 1px solid rgba(157, 126, 255, 0.56);
    border-radius: 50%;
    color: #d9caff;
    font-size: clamp(40px, 7vw, 78px);
    text-shadow: 0 0 28px #8b5cf6;
    background: radial-gradient(circle, rgba(118, 73, 255, 0.45), rgba(31, 25, 83, 0.18) 62%, transparent 70%);
    box-shadow: 0 0 45px rgba(113, 75, 244, 0.3), inset 0 0 32px rgba(143, 109, 255, 0.2);
    transform: translateY(-50%);
}

.hero h1 {
    margin: 7px 0 8px;
    font-size: clamp(30px, 4.1vw, 48px);
    line-height: 1.12;
    letter-spacing: -0.035em;
    text-shadow: none;
}

.hero p {
    max-width: 580px;
    margin: 0;
    color: #c0c5e0 !important;
    font-size: 15px;
}

.hero-kicker {
    color: #b7a2ff;
    font-size: 11px;
    font-weight: 750;
    letter-spacing: 0.16em;
}

h1, h2, h3, h4 {
    color: #f5f5ff !important;
    letter-spacing: -0.02em;
}

[data-testid="stMetric"] {
    min-height: 112px;
    border: 1px solid var(--surface-border);
    border-radius: 18px;
    padding: 18px 20px;
    background: linear-gradient(145deg, rgba(22, 26, 58, 0.96), rgba(13, 16, 38, 0.98));
    box-shadow: inset 0 1px rgba(255,255,255,.035);
}

[data-testid="stMetricLabel"] {
    color: var(--text-muted) !important;
}

[data-testid="stMetricValue"] {
    color: #f7f4ff !important;
}

.tool-card {
    min-height: 145px;
    border: 1px solid var(--surface-border);
    border-radius: 18px;
    padding: 21px;
    background: linear-gradient(145deg, rgba(21, 25, 55, 0.98), rgba(12, 15, 36, 0.98)) !important;
    box-shadow: inset 0 1px rgba(255,255,255,.035);
}

.tool-card:hover {
    transform: translateY(-3px);
    border-color: rgba(167, 139, 250, 0.7);
    box-shadow: 0 12px 30px rgba(7, 5, 29, 0.36), 0 0 22px rgba(139, 92, 246, 0.13);
}

.tool-card h3 {
    color: #d9caff !important;
    font-size: 17px;
}

.tool-card p {
    color: #aeb5d2 !important;
    font-size: 13px;
    line-height: 1.65;
}

.stButton > button {
    border: 1px solid rgba(182, 157, 255, 0.55) !important;
    border-radius: 12px;
    background: linear-gradient(105deg, #7138df, #5630ba) !important;
    box-shadow: 0 7px 20px rgba(91, 49, 194, 0.2);
}

.stButton > button:hover {
    border-color: #c4b5fd !important;
    background: linear-gradient(105deg, #8955f3, #6342cf) !important;
    box-shadow: 0 9px 24px rgba(117, 75, 232, 0.32);
}

.stTextInput input,
.stTextArea textarea,
.stChatInput textarea,
[data-baseweb="select"] > div {
    background: #0e1129 !important;
    border-color: rgba(131, 143, 209, 0.26) !important;
}

[data-testid="stChatMessage"] {
    border-color: rgba(126, 103, 220, 0.22) !important;
    border-radius: 18px !important;
    background: linear-gradient(145deg, #121631, #0e1128) !important;
}

[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    border-left-color: #8b5cf6 !important;
    background: linear-gradient(120deg, #1a1740, #11132d) !important;
}

[data-testid="chatAvatarIcon-assistant"],
[data-testid="chatAvatarIcon-user"] {
    color: #b49aff !important;
}

[data-testid="stChatInput"] {
    border-color: rgba(148, 115, 255, 0.48) !important;
    background: #0d1028 !important;
    box-shadow: 0 0 22px rgba(103, 69, 215, 0.12);
}

hr {
    border-color: rgba(131, 103, 255, 0.2) !important;
}

@media (max-width: 720px) {
    .hero { min-height: 185px; }
    .hero::after { right: -38px; opacity: 0.45; }
}

/* StudyBuddy red and warm gold theme from the supplied reference. */
:root {
    --surface: #160b0a;
    --surface-raised: #21100e;
    --surface-border: rgba(255, 174, 51, 0.28);
    --accent: #ef2b25;
    --accent-bright: #ffc14d;
    --text-muted: #c9b9b2;
}

.stApp {
    background:
        radial-gradient(ellipse at 70% 7%, rgba(133, 20, 14, 0.28), transparent 35%),
        radial-gradient(ellipse at 5% 85%, rgba(109, 30, 12, 0.2), transparent 32%),
        #090605 !important;
}

header[data-testid="stHeader"] { background: rgba(9, 6, 5, 0.94); }

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #170907, #0c0706 78%, #160907) !important;
    border-right: 1px solid rgba(255, 74, 40, 0.5) !important;
    box-shadow: 8px 0 35px rgba(114, 19, 11, 0.14);
}

.brand-mark {
    color: #ffe09a;
    border-color: rgba(255, 194, 77, 0.72);
    background: radial-gradient(circle at 35% 25%, #a94b0c, #35110b 72%);
    box-shadow: 0 0 22px rgba(255, 135, 24, 0.34);
}

.brand-name { color: #fff8ec; letter-spacing: 0.1em; }
.brand-caption { color: #c6a99a; }

[data-testid="stSidebar"] [role="radiogroup"] label {
    color: #d6c6bf !important;
    border-radius: 11px;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(238, 54, 35, 0.14);
    color: #fff8ef !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(100deg, rgba(193, 31, 22, 0.58), rgba(86, 21, 13, 0.55));
    border-color: rgba(255, 125, 71, 0.58);
    box-shadow: inset 3px 0 #ffbd4a, 0 6px 22px rgba(164, 26, 14, 0.2);
}

[data-testid="stSidebar"] [role="radiogroup"] > label::before {
    width: 22px;
    color: #ffc14d;
    font-size: 17px;
    text-align: center;
}

[data-testid="stSidebar"] [role="radiogroup"] > label:nth-of-type(1)::before { content: "⌂"; }
[data-testid="stSidebar"] [role="radiogroup"] > label:nth-of-type(2)::before { content: "✦"; }
[data-testid="stSidebar"] [role="radiogroup"] > label:nth-of-type(3)::before { content: "▤"; }
[data-testid="stSidebar"] [role="radiogroup"] > label:nth-of-type(4)::before { content: "◉"; }
[data-testid="stSidebar"] [role="radiogroup"] > label:nth-of-type(5)::before { content: "♜"; }
[data-testid="stSidebar"] [role="radiogroup"] > label:nth-of-type(6)::before { content: "◷"; }

.hero {
    min-height: 245px;
    border-color: rgba(255, 100, 46, 0.8);
    background:
        radial-gradient(ellipse at 76% 74%, rgba(255, 91, 18, 0.28), transparent 32%),
        radial-gradient(ellipse at 83% 25%, rgba(201, 21, 14, 0.46), transparent 40%),
        linear-gradient(110deg, #270b08 0%, #42100a 48%, #160907 100%);
    box-shadow: 0 16px 45px rgba(68, 11, 5, 0.35), inset 0 1px rgba(255, 221, 170, .08);
    animation: none !important;
}

.hero::after {
    content: "✧";
    border-color: rgba(255, 177, 67, 0.72);
    color: #ffe0a0;
    text-shadow: 0 0 30px #ff7a20;
    background: radial-gradient(circle, rgba(255, 113, 29, 0.48), rgba(108, 23, 11, 0.24) 62%, transparent 70%);
    box-shadow: 0 0 48px rgba(255, 80, 18, 0.35), inset 0 0 34px rgba(255, 160, 47, 0.2);
}

.hero h1 {
    color: #fff5ed !important;
    font-family: Georgia, "Times New Roman", serif;
    font-style: italic;
    font-weight: 600;
    text-shadow: 0 0 20px rgba(255, 140, 79, 0.3);
}

.hero-kicker { color: #ffc14d; }
.hero p { color: #e1ccc2 !important; }

h1, h2, h3, h4 { color: #fff5ec !important; }

[data-testid="stMetric"] {
    border-color: rgba(255, 160, 52, 0.4);
    border-radius: 17px;
    background: linear-gradient(145deg, rgba(48, 19, 13, 0.98), rgba(22, 11, 9, 0.98));
    box-shadow: inset 0 1px rgba(255, 224, 171, .05), 0 8px 22px rgba(0,0,0,.15);
}

[data-testid="stMetricValue"] { color: #fff7ed !important; }
[data-testid="stMetricLabel"] { color: #d6bdb0 !important; }

.tool-card {
    border-color: rgba(255, 130, 48, 0.35);
    border-radius: 17px;
    background: linear-gradient(145deg, rgba(42, 17, 12, 0.98), rgba(19, 10, 8, 0.98)) !important;
    animation: none !important;
}

.tool-card h3 { color: #ffd078 !important; }
.tool-card p { color: #d1bdb4 !important; }

.tool-card:hover {
    border-color: rgba(255, 186, 70, 0.82);
    box-shadow: 0 12px 30px rgba(7, 3, 2, 0.4), 0 0 20px rgba(220, 58, 20, 0.17);
}

.stButton > button {
    border-color: rgba(255, 155, 73, 0.7) !important;
    background: linear-gradient(105deg, #c51d17, #83130f) !important;
    box-shadow: 0 7px 20px rgba(164, 25, 13, 0.22);
}

.stButton > button:hover {
    border-color: #ffd078 !important;
    background: linear-gradient(105deg, #ec3927, #a51b13) !important;
    box-shadow: 0 9px 24px rgba(217, 55, 24, 0.3);
}

.stTextInput input,
.stTextArea textarea,
.stChatInput textarea,
[data-baseweb="select"] > div {
    background: #170c0a !important;
    border-color: rgba(255, 126, 66, 0.36) !important;
}

[data-testid="stChatMessage"] {
    border-color: rgba(255, 116, 54, 0.28) !important;
    background: linear-gradient(145deg, #24110e, #160b09) !important;
    animation: none !important;
}

[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    border-left-color: #ff5540 !important;
    background: linear-gradient(120deg, #43110f, #210d0b) !important;
}

[data-testid="chatAvatarIcon-assistant"],
[data-testid="chatAvatarIcon-user"] { color: #ffb54f !important; }

[data-testid="stChatInput"] {
    border-color: rgba(255, 104, 58, 0.72) !important;
    background: #160a08 !important;
    box-shadow: 0 0 22px rgba(208, 43, 23, 0.15);
}

hr { border-color: rgba(255, 128, 49, 0.24) !important; }

@media (max-width: 720px) {
    .hero { min-height: 205px; }
    .hero::after { right: -42px; opacity: 0.35; }
}
</style>
""",
    unsafe_allow_html=True,
)
# ---------------- SIDEBAR ----------------

def retake_saved_quiz(quiz_id):
    record = get_quiz_record(quiz_id)
    if record is None:
        return

    attempt_id = save_quiz_history(
        record["quiz_type"],
        record["source_name"],
        record["source_hash"],
        record["settings"],
        record["questions"],
        retake_of_id=record["id"],
    )

    if record["quiz_type"] == "mcq":
        st.session_state["generated_mcq_questions"] = record["questions"]
        st.session_state["generated_mcq_index"] = 0
        st.session_state["generated_mcq_answers"] = {}
        st.session_state["generated_mcq_submitted"] = {}
        st.session_state["generated_mcq_run_id"] = (
            st.session_state.get("generated_mcq_run_id", 0) + 1
        )
        st.session_state["generated_mcq_history_id"] = attempt_id
        st.session_state["navigation"] = "MCQ Generator"
    else:
        st.session_state["interactive_quiz_questions"] = record["questions"]
        st.session_state["interactive_quiz_index"] = 0
        st.session_state["interactive_quiz_answers"] = {}
        st.session_state["interactive_quiz_submitted"] = {}
        st.session_state["interactive_quiz_run_id"] = (
            st.session_state.get("interactive_quiz_run_id", 0) + 1
        )
        st.session_state["interactive_quiz_history_id"] = attempt_id
        st.session_state["navigation"] = "Interactive Quiz"

st.sidebar.markdown(
    """
    <div class="brand-lockup">
        <div class="brand-mark">✦</div>
        <div>
            <div class="brand-name">STUDBUDDY</div>
            <div class="brand-caption">Learn · Practice · Excel</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "AI Study Chat",
        "Notes Summarizer",
        "MCQ Generator",
        "Interactive Quiz",
        "Query History"
    ],
    key="navigation",
)

previous_page = st.session_state.get("_last_navigation_page")
navigation_changed = previous_page is not None and previous_page != page
st.session_state["_last_navigation_page"] = page

if navigation_changed:
    st.markdown(
        """
        <style>
        @keyframes navigation-slide-in {
            from { opacity: 0; transform: translateX(18px); }
            to { opacity: 1; transform: translateX(0); }
        }
        @media (prefers-reduced-motion: no-preference) {
            .main .block-container {
                animation: navigation-slide-in 360ms cubic-bezier(.2,.75,.25,1) both;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

st.sidebar.divider()
st.sidebar.caption("Version 1.0 | Built with Python")


# ---------------- HOME DASHBOARD ----------------

if page == "Home":

    st.markdown("""
    <div class="hero">
        <div>
            <div class="hero-kicker">YOUR AI STUDY BUDDY</div>
            <h1>Good evening!<br>Let’s make today count.</h1>
            <p>Your AI study buddy is here to guide you. Ask questions, explore your notes, and keep moving toward your goals.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("📊 Your Learning Overview")

    col1, col2, col3 = st.columns(3)

    lifetime_activity = get_study_activity_counts()
    col1.metric("Study Actions", lifetime_activity["total"])
    col2.metric("Quizzes Completed", lifetime_activity["quizzes_completed"])
    col3.metric("Notes Generated", lifetime_activity.get("notes_generated", 0))

    st.divider()

    st.subheader("🚀 Your Learning Tools")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="tool-card">
            <h3>💬 AI Study Chat</h3>
            <p>Ask questions and understand difficult topics
            with AI assistance.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="tool-card">
            <h3>📚 Notes Summarizer</h3>
            <p>Convert lengthy study notes into simple,
            understandable summaries.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="tool-card">
            <h3>🧠 MCQ Generator</h3>
            <p>Generate practice questions from your
            study materials.</p>
        </div>
        """, unsafe_allow_html=True)

    col4, col5 = st.columns(2)

    with col4:
        st.markdown("""
        <div class="tool-card">
            <h3>🎯 Interactive Quiz</h3>
            <p>Test your knowledge and evaluate
            your understanding.</p>
        </div>
        """, unsafe_allow_html=True)

    with col5:
        st.markdown("""
        <div class="tool-card">
            <h3>🕒 Query History</h3>
            <p>Review your previous questions
            and learning sessions.</p>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    st.subheader("📈 Today's Study Progress")

    @st.fragment(run_every="15s")
    def render_live_study_progress():
        today_activity = get_study_activity_counts(today_only=True)
        daily_goal = 5
        completed_actions = today_activity["total"]

        st.progress(min(completed_actions / daily_goal, 1.0))
        st.caption(
            f"{completed_actions} study actions today · daily goal: {daily_goal}. "
            "Chat questions, generated notes, and completed quizzes count."
        )

        progress_col1, progress_col2, progress_col3 = st.columns(3)
        progress_col1.metric(
            "Chat questions", today_activity.get("chat_question", 0)
        )
        progress_col2.metric(
            "Notes generated", today_activity.get("notes_generated", 0)
        )
        progress_col3.metric(
            "Quizzes completed", today_activity["quizzes_completed"]
        )

    render_live_study_progress()


# ---------------- AI STUDY CHAT ----------------

elif page == "AI Study Chat":

    st.title("💬 AI Study Chat")
    st.caption("Ask questions and understand difficult topics.")

    # ---------------- SESSION STATE ----------------

    if "conversation_id" not in st.session_state:
        st.session_state.conversation_id = None

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    if "conversation_selector" not in st.session_state:
        st.session_state.conversation_selector = None

    # ---------------- HELPER FUNCTIONS ----------------

    def load_messages(cid):
        return [
            {"role": role, "content": content}
            for role, content in get_messages(cid)
        ]

    def load_selected_conversation():
        selected_id = st.session_state.conversation_selector

        if selected_id is not None:
            st.session_state.conversation_id = selected_id
            st.session_state.chat_messages = load_messages(selected_id)

    # ---------------- CONVERSATION INITIALIZATION ----------------

    conversations = get_conversations()
    conversation_ids = [c[0] for c in conversations]

    if not conversation_ids:
        new_id = create_conversation("New Chat")

        st.session_state.conversation_id = new_id
        st.session_state.conversation_selector = new_id
        st.session_state.chat_messages = []

        st.rerun()

    # Validate selected conversation
    if st.session_state.conversation_id not in conversation_ids:

        st.session_state.conversation_id = conversation_ids[0]
        st.session_state.chat_messages = load_messages(
            conversation_ids[0]
        )

    if st.session_state.conversation_selector not in conversation_ids:
        st.session_state.conversation_selector = (
            st.session_state.conversation_id
        )

    # ---------------- NEW CHAT ----------------

    if st.button("➕ New Chat", key="new_chat_button"):

        new_id = create_conversation("New Chat")

        st.session_state.conversation_id = new_id
        st.session_state.conversation_selector = new_id
        st.session_state.chat_messages = []

        st.rerun()

    # ---------------- SIDEBAR HISTORY ----------------

    st.sidebar.subheader("📚 Conversation History")

    st.sidebar.selectbox(
        "Select a conversation",
        options=conversation_ids,
        format_func=lambda x: next(
            c[1] for c in conversations if c[0] == x
        ),
        key="conversation_selector",
        on_change=load_selected_conversation
    )

    st.sidebar.divider()

    st.sidebar.subheader("⚙️ Manage Chat")

    # ---------------- RENAME CHAT ----------------

    with st.sidebar.expander("✏️ Rename Chat"):

        new_title = st.text_input(
            "New conversation name",
            key="rename_title"
        )

        if st.button("Save New Name", key="rename_button"):

            if new_title.strip():

                update_conversation_title(
                    st.session_state.conversation_id,
                    new_title.strip()
                )

                st.success("Chat renamed successfully!")
                st.rerun()

            else:
                st.warning("Please enter a chat name.")

    # ---------------- DELETE CHAT ----------------

    with st.sidebar.expander("🗑️ Delete Chat"):

        st.warning("This permanently deletes this conversation.")

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this chat",
            key="confirm_delete"
        )

        if st.button(
            "Delete Conversation",
            disabled=not confirm_delete,
            key="delete_button"
        ):

            delete_conversation(
                st.session_state.conversation_id
            )

            remaining = get_conversations()

            if remaining:
                next_id = remaining[0][0]
                next_messages = load_messages(next_id)

            else:
                next_id = create_conversation("New Chat")
                next_messages = []

            st.session_state.conversation_id = next_id
            st.session_state.conversation_selector = next_id
            st.session_state.chat_messages = next_messages

            st.rerun()

    # ---------------- CLEAR CHAT ----------------

    with st.sidebar.expander("🧹 Clear Chat"):

        st.warning(
            "This removes all messages but keeps the conversation."
        )

        confirm_clear = st.checkbox(
            "Confirm clearing messages",
            key="confirm_clear"
        )

        if st.button(
            "Clear Messages",
            disabled=not confirm_clear,
            key="clear_button"
        ):

            clear_conversation(
                st.session_state.conversation_id
            )

            st.session_state.chat_messages = []

            st.rerun()

    # ---------------- DISPLAY MESSAGES ----------------

    for message in st.session_state.chat_messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # ---------------- CHAT INPUT ----------------

    prompt = st.chat_input("Ask a study question...")

    if prompt:

        cid = st.session_state.conversation_id

        user_message = {
            "role": "user",
            "content": prompt
        }

        st.session_state.chat_messages.append(user_message)

        save_message(cid, "user", prompt)

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                reply = get_ai_response(
                    st.session_state.chat_messages
                )

            st.markdown(reply)

        assistant_message = {
            "role": "assistant",
            "content": reply
        }

        st.session_state.chat_messages.append(assistant_message)

        save_message(cid, "assistant", reply)

        if not reply.startswith("AI Error:"):
            log_study_activity("chat_question")

        # ---------------- AUTO TITLE ----------------

        latest_conversations = get_conversations()

        current_chat = next(
            (c for c in latest_conversations if c[0] == cid),
            None
        )

        if (
            current_chat
            and current_chat[1] == "New Chat"
            and not reply.startswith("AI Error:")
        ):
            first_response_line = next(
                (line.strip() for line in reply.splitlines() if line.strip()),
                "",
            )
            sentence_end = next(
                (
                    index + 1
                    for index, character in enumerate(first_response_line)
                    if character in ".!?"
                ),
                len(first_response_line),
            )
            response_title = (
                first_response_line[:sentence_end]
                .lstrip("#*- ")
                .replace("**", "")
                .replace("`", "")
                .strip()
            )

            if response_title:
                if len(response_title) > 40:
                    shortened_title = response_title[:37].rsplit(" ", 1)[0]
                    response_title = (
                        shortened_title or response_title[:37]
                    ).rstrip(".,:;!? ") + "..."

                update_conversation_title(cid, response_title)
                st.rerun()

# ---------------- NOTES SUMMARIZER ----------------

elif page == "Notes Summarizer":

    st.title("📚 Notes Summarizer")

    st.caption(
        "Convert lengthy study materials into clear, "
        "exam-oriented notes using Gemini AI."
    )

    from notes_summarizer import (
        generate_notes,
        extract_pdf_text,
        create_summary_pdf
    )
    from database import save_generated_notes, get_generated_notes

    st.divider()

    # ---------------- INPUT METHOD ----------------

    input_method = st.radio(
        "Choose your input method",
        ["Paste Text", "Upload File"],
        horizontal=True
    )

    source_text = ""
    source_name = "Pasted text"

    if input_method == "Paste Text":

        source_text = st.text_area(
            "Paste your study material here",
            height=250,
            placeholder="Paste your textbook content, class notes or study material..."
        )

    else:

        source_name = "Uploaded file"

        uploaded_file = st.file_uploader(
            "Upload your study material",
            type=["pdf", "txt"]
        )

        if uploaded_file is not None:

            source_name = uploaded_file.name

            if uploaded_file.name.lower().endswith(".pdf"):

                try:
                    source_text = extract_pdf_text(uploaded_file)

                    if source_text:
                        st.success("PDF text extracted successfully!")

                    else:
                        st.warning(
                            "No selectable text found. "
                            "This PDF may be scanned or image-based."
                        )

                except Exception as e:
                    st.error(f"Unable to read PDF: {e}")

            elif uploaded_file.name.lower().endswith(".txt"):

                try:
                    source_text = uploaded_file.getvalue().decode(
                        "utf-8-sig"
                    )

                    st.success("Text file uploaded successfully!")

                except UnicodeDecodeError:
                    st.error("Unable to read this text file encoding.")

    # ---------------- SUMMARY STYLE ----------------

    st.subheader("⚙️ Summary Settings")

    note_type = st.selectbox(
        "Choose your notes style",
        [
            "Simple and Easy Explanation",
            "Exam-Oriented Notes",
            "Quick Revision Notes"
        ]
    )

    # ---------------- GENERATE NOTES ----------------

    if st.button(
        "✨ Generate Study Notes",
        use_container_width=True
    ):

        if not source_text.strip():

            st.warning("Please provide some study material first.")

        else:

            with st.spinner("Gemini is preparing your study notes..."):

                result = generate_notes(
                    source_text,
                    note_type
                )

                if result.startswith("AI Error:"):

                    st.error(result)

                else:

                    save_generated_notes(
                        source_name,
                        note_type,
                        result
                    )
                    log_study_activity("notes_generated")
                    st.success("Your notes were saved to history.")

    # ---------------- DISPLAY RESULTS ----------------

    notes_history = get_generated_notes()

    if notes_history:

        st.divider()

        st.subheader("📖 Generated Notes History")

        for note_id, saved_source, saved_type, content, created_at in notes_history:
            heading = f"{saved_source} · {saved_type} · {created_at}"

            with st.expander(heading):
                st.markdown(content)

                col1, col2 = st.columns(2)

                with col1:
                    st.download_button(
                        label="📄 Download PDF",
                        data=create_summary_pdf(content),
                        file_name=f"AI_Study_Notes_{note_id}.pdf",
                        mime="application/pdf",
                        use_container_width=True,
                        key=f"notes_pdf_{note_id}"
                    )

                with col2:
                    st.download_button(
                        label="📝 Download TXT",
                        data=content,
                        file_name=f"AI_Study_Notes_{note_id}.txt",
                        mime="text/plain",
                        use_container_width=True,
                        key=f"notes_txt_{note_id}"
                    )

# ---------------- MCQ GENERATOR ----------------

elif page == "MCQ Generator":

    from mcq_generator import generate_mcqs
    from notes_summarizer import extract_pdf_text

    st.title("🧠 MCQ Generator")
    st.caption("Turn your study material into an interactive practice test.")

    state_defaults = {
        "generated_mcq_questions": None,
        "generated_mcq_index": 0,
        "generated_mcq_answers": {},
        "generated_mcq_submitted": {},
        "generated_mcq_run_id": 0,
        "generated_mcq_history_id": None,
    }
    for state_key, default_value in state_defaults.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = default_value

    with st.container(border=True):
        st.subheader("Create your test")

        input_method = st.radio(
            "Study material input",
            ["Paste text", "Upload file"],
            horizontal=True,
            key="mcq_input_method",
        )

        source_text = ""
        source_name = "Pasted text"
        if input_method == "Paste text":
            source_text = st.text_area(
                "Study material",
                height=210,
                placeholder="Paste your notes or textbook content here...",
                key="mcq_source_text",
            )
        else:
            source_name = "Uploaded file"
            uploaded_material = st.file_uploader(
                "Upload a PDF or text file",
                type=["pdf", "txt"],
                key="mcq_source_file",
            )
            if uploaded_material is not None:
                source_name = uploaded_material.name
                if uploaded_material.name.lower().endswith(".pdf"):
                    try:
                        source_text = extract_pdf_text(uploaded_material)
                        if not source_text:
                            st.warning(
                                "No selectable text was found. "
                                "This PDF may be scanned or image-based."
                            )
                    except Exception as error:
                        st.error(f"Could not read the PDF: {error}")
                else:
                    try:
                        source_text = uploaded_material.getvalue().decode("utf-8-sig")
                    except UnicodeDecodeError:
                        st.error("Could not read this text file as UTF-8.")

        settings_col1, settings_col2 = st.columns(2)
        with settings_col1:
            question_count = st.selectbox(
                "Number of questions", [5, 10, 15, 20], key="mcq_count"
            )
        with settings_col2:
            difficulty = st.selectbox(
                "Difficulty", ["Easy", "Medium", "Hard"], key="mcq_difficulty"
            )

        if st.button("Generate practice test", width="stretch", key="generate_mcq_test"):
            if not source_text.strip():
                st.warning("Add study material before generating a test.")
            else:
                source_hash = hashlib.sha256(
                    " ".join(source_text.split()).casefold().encode("utf-8")
                ).hexdigest()
                previous_questions = get_prior_quiz_questions(
                    "mcq", source_hash, limit=10
                )[:40]
                with st.spinner("Creating questions from your material..."):
                    result = generate_mcqs(
                        source_text,
                        question_count,
                        difficulty,
                        previous_questions=previous_questions,
                        variation_id=uuid.uuid4().hex,
                    )

                if isinstance(result, str):
                    st.error(result)
                else:
                    st.session_state.generated_mcq_questions = result["questions"]
                    st.session_state.generated_mcq_history_id = save_quiz_history(
                        "mcq",
                        source_name,
                        source_hash,
                        {
                            "question_count": question_count,
                            "difficulty": difficulty,
                        },
                        result["questions"],
                    )
                    st.session_state.generated_mcq_index = 0
                    st.session_state.generated_mcq_answers = {}
                    st.session_state.generated_mcq_submitted = {}
                    st.session_state.generated_mcq_run_id += 1
                    st.rerun()

    questions = st.session_state.generated_mcq_questions
    if questions:
        st.divider()
        current_index = st.session_state.generated_mcq_index
        total_questions = len(questions)

        if current_index >= total_questions:
            answers = st.session_state.generated_mcq_answers
            score = sum(
                answers.get(i) == question["correct_answer"]
                for i, question in enumerate(questions)
            )
            history_id = st.session_state.generated_mcq_history_id
            if history_id is not None:
                complete_quiz_history(history_id, score, total_questions)
                log_study_activity("quiz_completed", f"quiz:{history_id}")
            percentage = score / total_questions * 100

            st.subheader("Test complete")
            result_col1, result_col2 = st.columns(2)
            result_col1.metric("Score", f"{score} / {total_questions}")
            result_col2.metric("Result", f"{percentage:.0f}%")

            if percentage >= 80:
                st.success("Excellent work. You have a strong grasp of this material.")
            elif percentage >= 50:
                st.info("Good effort. Review the missed answers and try again.")
            else:
                st.warning("Review the material and give the test another try.")

            with st.expander("Review your answers"):
                for review_index, question in enumerate(questions):
                    correct_index = question["correct_answer"]
                    selected_index = answers.get(review_index)
                    st.markdown(f"**{review_index + 1}. {question['question']}**")
                    if selected_index is not None:
                        st.write(f"Your answer: {question['options'][selected_index]}")
                    st.write(f"Correct answer: {question['options'][correct_index]}")
                    st.caption(question["explanation"])
                    if review_index < total_questions - 1:
                        st.divider()

            if st.button("Start a new test", width="stretch", key="restart_mcq_test"):
                st.session_state.generated_mcq_questions = None
                st.session_state.generated_mcq_index = 0
                st.session_state.generated_mcq_answers = {}
                st.session_state.generated_mcq_submitted = {}
                st.session_state.generated_mcq_history_id = None
                st.rerun()
        else:
            question = questions[current_index]
            is_submitted = current_index in st.session_state.generated_mcq_submitted
            st.progress((current_index + int(is_submitted)) / total_questions)
            st.caption(f"Question {current_index + 1} of {total_questions}")

            with st.container(border=True):
                st.subheader(question["question"])
                selected_answer = st.radio(
                    "Choose one answer",
                    options=list(range(4)),
                    format_func=lambda choice: (
                        f"{chr(65 + choice)}. {question['options'][choice]}"
                    ),
                    index=None,
                    disabled=is_submitted,
                    key=(
                        f"generated_mcq_choice_"
                        f"{st.session_state.generated_mcq_run_id}_{current_index}"
                    ),
                )

                if not is_submitted:
                    if st.button(
                        "Check answer", width="stretch", key=f"submit_mcq_{current_index}"
                    ):
                        if selected_answer is None:
                            st.warning("Choose an answer first.")
                        else:
                            st.session_state.generated_mcq_answers[current_index] = selected_answer
                            st.session_state.generated_mcq_submitted[current_index] = True
                            st.rerun()
                else:
                    correct_index = question["correct_answer"]
                    if st.session_state.generated_mcq_answers[current_index] == correct_index:
                        st.success("Correct!")
                    else:
                        st.error(
                            f"Correct answer: {chr(65 + correct_index)}. "
                            f"{question['options'][correct_index]}"
                        )
                    st.info(question["explanation"])

                    button_label = (
                        "See final results"
                        if current_index == total_questions - 1
                        else "Next question"
                    )
                    if st.button(
                        button_label,
                        width="stretch",
                        key=f"next_mcq_{current_index}",
                    ):
                        st.session_state.generated_mcq_index += 1
                        st.rerun()

# ---------------- INTERACTIVE QUIZ ----------------

elif page == "Interactive Quiz":

    from interactive_quiz import (
        QUESTION_TYPES,
        check_answer,
        generate_interactive_quiz,
    )
    from notes_summarizer import extract_pdf_text
    from quiz_render import render_question

    st.title("🎯 Interactive Quiz")
    st.caption("Practice with different question styles and get feedback as you go.")

    state_defaults = {
        "interactive_quiz_questions": None,
        "interactive_quiz_index": 0,
        "interactive_quiz_answers": {},
        "interactive_quiz_submitted": {},
        "interactive_quiz_run_id": 0,
        "interactive_quiz_history_id": None,
    }
    for state_key, default_value in state_defaults.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = default_value

    type_labels = {
        "fill_blank": "Fill in the blank",
        "true_false": "True or false",
        "match_following": "Match the following",
        "ordering": "Arrange in order",
        "assertion_reason": "Assertion and reason",
        "multiple_select": "Select multiple answers",
        "numerical": "Numerical answer",
        "scenario": "Scenario question",
        "short_answer": "Short answer",
    }

    def format_quiz_answer(question, answer):
        if answer is None:
            return "No answer"

        kind = question["type"]
        data = question.get("data", {})

        if kind in ("assertion_reason", "scenario"):
            options = data.get("options", [])
            if isinstance(answer, int) and 0 <= answer < len(options):
                return f"{chr(65 + answer)}. {options[answer]}"
        elif kind == "multiple_select":
            options = data.get("options", [])
            return ", ".join(
                options[index]
                for index in answer
                if isinstance(index, int) and 0 <= index < len(options)
            ) or "No answer"
        elif kind == "numerical":
            unit = data.get("unit", "")
            return f"{answer} {unit}".strip()
        elif kind == "ordering":
            return " → ".join(str(item) for item in answer)
        elif kind == "match_following":
            return "; ".join(f"{left}: {right}" for left, right in answer.items())
        elif isinstance(answer, list):
            return " / ".join(str(item) for item in answer)
        elif isinstance(answer, bool):
            return "True" if answer else "False"

        return str(answer)

    with st.container(border=True):
        st.subheader("Build your quiz")

        input_method = st.radio(
            "Study material input",
            ["Paste text", "Upload file"],
            horizontal=True,
            key="interactive_quiz_input_method",
        )

        source_text = ""
        source_name = "Pasted text"
        if input_method == "Paste text":
            source_text = st.text_area(
                "Study material",
                height=210,
                placeholder="Paste your notes or textbook content here...",
                key="interactive_quiz_source_text",
            )
        else:
            source_name = "Uploaded file"
            uploaded_material = st.file_uploader(
                "Upload a PDF or text file",
                type=["pdf", "txt"],
                key="interactive_quiz_source_file",
            )
            if uploaded_material is not None:
                source_name = uploaded_material.name
                if uploaded_material.name.lower().endswith(".pdf"):
                    try:
                        source_text = extract_pdf_text(uploaded_material)
                        if not source_text:
                            st.warning(
                                "No selectable text was found. "
                                "This PDF may be scanned or image-based."
                            )
                    except Exception as error:
                        st.error(f"Could not read the PDF: {error}")
                else:
                    try:
                        source_text = uploaded_material.getvalue().decode("utf-8-sig")
                    except UnicodeDecodeError:
                        st.error("Could not read this text file as UTF-8.")

        settings_col1, settings_col2 = st.columns(2)
        with settings_col1:
            question_count = st.selectbox(
                "Number of questions", [5, 10, 15], key="interactive_quiz_count"
            )
            difficulty = st.selectbox(
                "Difficulty", ["Easy", "Medium", "Hard"],
                index=1,
                key="interactive_quiz_difficulty",
            )
        with settings_col2:
            exam_mode = st.selectbox(
                "Quiz mode",
                ["Learning Mode", "Competitive Mode", "Advanced Mode"],
                key="interactive_quiz_mode",
            )
            selected_types = st.multiselect(
                "Question formats",
                options=QUESTION_TYPES,
                default=QUESTION_TYPES,
                format_func=lambda kind: type_labels[kind],
                key="interactive_quiz_types",
            )

        if st.button(
            "Generate interactive quiz",
            width="stretch",
            key="generate_interactive_quiz",
        ):
            if not source_text.strip():
                st.warning("Add study material before generating a quiz.")
            elif not selected_types:
                st.warning("Select at least one question format.")
            else:
                source_hash = hashlib.sha256(
                    " ".join(source_text.split()).casefold().encode("utf-8")
                ).hexdigest()
                previous_questions = get_prior_quiz_questions(
                    "interactive", source_hash, limit=10
                )[:40]
                with st.spinner("Building your interactive quiz..."):
                    result = generate_interactive_quiz(
                        source_text=source_text,
                        question_count=question_count,
                        difficulty=difficulty,
                        exam_mode=exam_mode,
                        selected_types=selected_types,
                        previous_questions=previous_questions,
                        variation_id=uuid.uuid4().hex,
                    )

                if isinstance(result, str):
                    st.error(result)
                else:
                    st.session_state.interactive_quiz_questions = result["questions"]
                    st.session_state.interactive_quiz_history_id = save_quiz_history(
                        "interactive",
                        source_name,
                        source_hash,
                        {
                            "question_count": question_count,
                            "difficulty": difficulty,
                            "exam_mode": exam_mode,
                            "question_types": selected_types,
                        },
                        result["questions"],
                    )
                    st.session_state.interactive_quiz_index = 0
                    st.session_state.interactive_quiz_answers = {}
                    st.session_state.interactive_quiz_submitted = {}
                    st.session_state.interactive_quiz_run_id += 1
                    st.rerun()

    questions = st.session_state.interactive_quiz_questions
    if questions:
        st.divider()
        current_index = st.session_state.interactive_quiz_index
        total_questions = len(questions)

        if current_index >= total_questions:
            answers = st.session_state.interactive_quiz_answers
            score = sum(
                check_answer(question, answers[index])
                for index, question in enumerate(questions)
            )
            history_id = st.session_state.interactive_quiz_history_id
            if history_id is not None:
                complete_quiz_history(history_id, score, total_questions)
                log_study_activity("quiz_completed", f"quiz:{history_id}")
            percentage = score / total_questions * 100

            st.subheader("Quiz complete")
            result_col1, result_col2 = st.columns(2)
            result_col1.metric("Score", f"{score} / {total_questions}")
            result_col2.metric("Result", f"{percentage:.0f}%")

            if percentage >= 80:
                st.success("Excellent work. You have a strong grasp of this material.")
            elif percentage >= 50:
                st.info("Good effort. Review the missed answers and try again.")
            else:
                st.warning("Review the material and give the quiz another try.")

            with st.expander("Review your answers"):
                for review_index, question in enumerate(questions):
                    user_answer = answers[review_index]
                    correct_answer = question["correct_answer"]
                    st.markdown(
                        f"**{review_index + 1}. {question['question']}**"
                    )
                    st.write(
                        f"Your answer: {format_quiz_answer(question, user_answer)}"
                    )
                    st.write(
                        f"Expected answer: {format_quiz_answer(question, correct_answer)}"
                    )
                    st.caption(question["explanation"])
                    if review_index < total_questions - 1:
                        st.divider()

            if st.button(
                "Start a new quiz",
                width="stretch",
                key="restart_interactive_quiz",
            ):
                st.session_state.interactive_quiz_questions = None
                st.session_state.interactive_quiz_index = 0
                st.session_state.interactive_quiz_answers = {}
                st.session_state.interactive_quiz_submitted = {}
                st.session_state.interactive_quiz_history_id = None
                st.rerun()
        else:
            question = questions[current_index]
            is_submitted = current_index in st.session_state.interactive_quiz_submitted
            st.progress((current_index + int(is_submitted)) / total_questions)
            st.caption(f"Question {current_index + 1} of {total_questions}")

            with st.container(border=True):
                if not is_submitted:
                    user_answer = render_question(
                        question,
                        current_index,
                        st.session_state.interactive_quiz_run_id,
                    )
                    if st.button(
                        "Check answer",
                        width="stretch",
                        key=(
                            f"submit_interactive_quiz_"
                            f"{st.session_state.interactive_quiz_run_id}_{current_index}"
                        ),
                    ):
                        if user_answer is None:
                            st.warning("Complete your answer before submitting.")
                        else:
                            st.session_state.interactive_quiz_answers[current_index] = user_answer
                            st.session_state.interactive_quiz_submitted[current_index] = True
                            st.rerun()
                else:
                    user_answer = st.session_state.interactive_quiz_answers[current_index]
                    correct_answer = question["correct_answer"]
                    if check_answer(question, user_answer):
                        st.success("Correct!")
                    else:
                        st.error(
                            "Not quite. Expected answer: "
                            f"{format_quiz_answer(question, correct_answer)}"
                        )
                    st.info(question["explanation"])

                    next_label = (
                        "See final results"
                        if current_index == total_questions - 1
                        else "Next question"
                    )
                    if st.button(
                        next_label,
                        width="stretch",
                        key=(
                            f"next_interactive_quiz_"
                            f"{st.session_state.interactive_quiz_run_id}_{current_index}"
                        ),
                    ):
                        st.session_state.interactive_quiz_index += 1
                        st.rerun()

# ---------------- QUERY HISTORY ----------------

elif page == "Query History":

    st.title("🕘 Query History")
    st.caption("Find and revisit your saved AI Study Chat conversations.")

    search_text = st.text_input(
        "Search conversations",
        placeholder="Search a title, question, or answer...",
        key="query_history_search",
    ).strip().casefold()

    conversations = get_conversations()
    history_items = []
    user_message_count = 0

    for conversation_id, title, created_at in conversations:
        messages = get_messages(conversation_id)
        user_message_count += sum(role == "user" for role, _ in messages)

        searchable_text = " ".join(
            [title, *(content for _, content in messages)]
        ).casefold()

        if not search_text or search_text in searchable_text:
            history_items.append(
                (conversation_id, title, created_at, messages)
            )

    metric_col1, metric_col2 = st.columns(2)
    metric_col1.metric("Saved conversations", len(conversations))
    metric_col2.metric("Questions asked", user_message_count)

    st.divider()

    if not conversations:
        st.info("No conversations have been saved yet. Start a chat to build your history.")
    elif not history_items:
        st.info("No conversations match that search. Try a different word or phrase.")
    else:
        st.caption(f"Showing {len(history_items)} conversation(s)")

        for conversation_id, title, created_at, messages in history_items:
            label = f"{title} · {created_at}"
            with st.expander(label):
                if not messages:
                    st.caption("This conversation has no messages yet.")
                else:
                    for role, content in messages:
                        display_role = role if role in ("user", "assistant") else "assistant"
                        with st.chat_message(display_role):
                            st.markdown(content)

    st.divider()
    st.subheader("Saved quizzes")
    quiz_records = get_quiz_history()
    matching_quizzes = []

    for record in quiz_records:
        quiz_search_text = " ".join([
            record["source_name"],
            record["quiz_type"],
            *(question.get("question", "") for question in record["questions"]),
        ]).casefold()
        if not search_text or search_text in quiz_search_text:
            matching_quizzes.append(record)

    if not quiz_records:
        st.info("Generated MCQ and interactive quizzes will be saved here.")
    elif not matching_quizzes:
        st.info("No saved quizzes match that search.")
    else:
        st.caption(f"Showing {len(matching_quizzes)} saved quiz attempt(s)")

        for record in matching_quizzes:
            quiz_label = (
                f"{'MCQ' if record['quiz_type'] == 'mcq' else 'Interactive'} · "
                f"{record['source_name']} · {record['created_at']}"
            )
            with st.expander(quiz_label):
                settings = record["settings"]
                st.caption(
                    f"{settings.get('difficulty', 'Difficulty not saved')} · "
                    f"{settings.get('question_count', len(record['questions']))} questions"
                )

                if record["completed"]:
                    st.write(
                        f"Previous score: {record['score']} / "
                        f"{record['total_questions']}"
                    )
                else:
                    st.write("Status: Not completed")

                for question_index, question in enumerate(record["questions"], start=1):
                    st.markdown(
                        f"**{question_index}. {question.get('question', 'Question')}**"
                    )
                    if record["quiz_type"] == "mcq":
                        for option_index, option in enumerate(question.get("options", [])):
                            st.write(f"{chr(65 + option_index)}. {option}")

                st.button(
                    "**Retake this quiz**",
                    width="stretch",
                    key=f"retake_saved_quiz_{record['id']}",
                    on_click=retake_saved_quiz,
                    args=(record["id"],),
                )
