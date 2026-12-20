import asyncio
import concurrent.futures
import hashlib
import html
import json
import math
import os
import re
import sqlite3
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime
from io import BytesIO
from typing import Literal, TypedDict

import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from groq import Groq
from gtts import gTTS
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from streamlit_mic_recorder import mic_recorder


# --------------------------------------------------
# 1. Page setup & pure white SaaS dashboard theme
# --------------------------------------------------

load_dotenv()

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "learnova_study.db")

st.set_page_config(
    page_title="Komal AI Studio — Voice & Study Assistant",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown(
    """
    <style>
        /* Hide default Streamlit chrome so it looks like a real standalone web app */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        [data-testid="stDecoration"] {display: none;}
        [data-testid="stStatusWidget"] {visibility: hidden;}

        /* Force pure white theme everywhere (no black/dark surfaces) */
        :root {
            color-scheme: light only;
        }
        html, body, .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stHeader"],
        [data-testid="stToolbar"],
        [data-testid="stBottom"],
        [data-testid="stSidebar"],
        [data-testid="stSidebar"] > div:first-child {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif !important;
        }
        [data-testid="stSidebar"] {
            border-right: 1px solid #E2E8F0 !important;
        }
        .block-container {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            padding-top: 1.25rem !important;
            padding-bottom: 2.5rem !important;
            max-width: 1280px !important;
        }
        h1, h2, h3, h4, h5, h6, p, span, label, li, div {
            color: #0F172A;
        }
        .stMarkdown p {
            line-height: 1.65;
        }

        /* Hero Header Banner */
        .learnova-header {
            background: linear-gradient(135deg, #FFFFFF 0%, #EFF6FF 100%);
            border: 1px solid #DBEAFE;
            border-radius: 18px;
            padding: 1.35rem 1.75rem;
            margin-bottom: 1.25rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 1rem;
            box-shadow: 0 4px 14px rgba(37, 99, 235, 0.06);
        }
        .learnova-brand {
            display: flex;
            align-items: center;
            gap: 1rem;
        }
        .learnova-logo {
            width: 50px;
            height: 50px;
            border-radius: 14px;
            background: linear-gradient(135deg, #2563EB 0%, #3B82F6 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.6rem;
            box-shadow: 0 4px 10px rgba(37, 99, 235, 0.22);
        }
        .learnova-title {
            margin: 0;
            font-size: 1.65rem;
            font-weight: 800;
            color: #0F172A !important;
            letter-spacing: -0.02em;
            line-height: 1.2;
        }
        .learnova-subtitle {
            margin: 0.2rem 0 0 0;
            font-size: 0.92rem;
            color: #475569 !important;
        }
        .learnova-badges {
            display: flex;
            gap: 0.5rem;
            flex-wrap: wrap;
        }
        .learnova-badge {
            background-color: #FFFFFF;
            border: 1px solid #BFDBFE;
            color: #1E40AF !important;
            font-size: 0.78rem;
            font-weight: 600;
            padding: 0.35rem 0.75rem;
            border-radius: 999px;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }

        /* KPI Strip */
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.75rem;
            margin-bottom: 1.25rem;
        }
        .kpi-card {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 0.85rem 1rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
        }
        .kpi-label {
            font-size: 0.75rem;
            font-weight: 600;
            color: #64748B !important;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }
        .kpi-value {
            font-size: 1.05rem;
            font-weight: 700;
            color: #0F172A !important;
            margin-top: 0.2rem;
        }

        /* Tabs */
        [data-baseweb="tab-list"] {
            background-color: #F8FAFC !important;
            border-radius: 12px;
            padding: 5px;
            border: 1px solid #E2E8F0;
            margin-bottom: 1rem;
        }
        [data-baseweb="tab"] {
            background-color: transparent !important;
            color: #475569 !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
            padding: 0.5rem 1.1rem !important;
        }
        [aria-selected="true"][data-baseweb="tab"] {
            background-color: #FFFFFF !important;
            color: #2563EB !important;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.07);
        }

        /* Bordered Containers, File Uploader & Expanders */
        [data-testid="stVerticalBlockBorderWrapper"],
        [data-testid="stExpander"] {
            background-color: #FFFFFF !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 14px !important;
            color: #0F172A !important;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.02);
        }
        [data-testid="stFileUploaderDropzone"] {
            background-color: #F8FAFC !important;
            border: 1.5px dashed #93C5FD !important;
            border-radius: 12px !important;
            color: #0F172A !important;
        }

        /* Inputs & Selectboxes */
        [data-baseweb="input"] > div,
        [data-baseweb="select"] > div,
        .stTextInput input {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            border-color: #CBD5E1 !important;
            border-radius: 10px !important;
        }

        /* Primary & Secondary Buttons */
        .stButton > button,
        .stDownloadButton > button {
            border-radius: 10px !important;
            font-weight: 600 !important;
            transition: all 0.15s ease;
        }
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%) !important;
            color: #FFFFFF !important;
            border: none !important;
            box-shadow: 0 2px 6px rgba(37, 99, 235, 0.25);
        }
        .stButton > button[kind="primary"]:hover {
            box-shadow: 0 4px 12px rgba(37, 99, 235, 0.35);
        }
        .stButton > button[kind="primary"] span,
        .stButton > button[kind="primary"] p {
            color: #FFFFFF !important;
        }
        .stButton > button[kind="secondary"],
        .stDownloadButton > button {
            background-color: #F8FAFC !important;
            color: #0F172A !important;
            border: 1px solid #CBD5E1 !important;
        }
        .stButton > button[kind="secondary"]:hover,
        .stDownloadButton > button:hover {
            background-color: #EFF6FF !important;
            border-color: #93C5FD !important;
            color: #1E40AF !important;
        }

        /* Cards & Pills */
        .learnova-card {
            background-color: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 1rem 1.25rem;
            margin-bottom: 0.75rem;
        }
        .learnova-card h4 {
            margin: 0 0 0.35rem 0;
            color: #1E40AF !important;
            font-size: 1rem;
        }
        .learnova-card p {
            margin: 0;
            color: #334155 !important;
            font-size: 0.92rem;
            line-height: 1.5;
        }
        .meta-pill {
            display: inline-block;
            background-color: #EFF6FF;
            border: 1px solid #BFDBFE;
            color: #1E40AF !important;
            font-size: 0.78rem;
            font-weight: 600;
            padding: 0.24rem 0.7rem;
            border-radius: 999px;
            margin-right: 0.4rem;
            margin-bottom: 0.5rem;
        }
        .route-pill {
            display: inline-block;
            background-color: #ECFDF5;
            border: 1px solid #A7F3D0;
            color: #065F46 !important;
            font-size: 0.78rem;
            font-weight: 600;
            padding: 0.24rem 0.7rem;
            border-radius: 999px;
            margin-right: 0.4rem;
            margin-bottom: 0.5rem;
        }
        .history-item {
            background-color: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            padding: 0.85rem 1rem;
            margin-bottom: 0.6rem;
        }
        .flashcard-front {
            background: linear-gradient(135deg, #EFF6FF 0%, #FFFFFF 100%);
            border: 1px solid #BFDBFE;
            border-radius: 12px;
            padding: 1rem 1.15rem;
            margin-bottom: 0.35rem;
            font-weight: 600;
            color: #1E3A8A !important;
        }
        .empty-state {
            background-color: #F8FAFC;
            border: 1.5px dashed #CBD5E1;
            border-radius: 14px;
            padding: 2.25rem 1.5rem;
            text-align: center;
        }
        .empty-state h4 {
            margin: 0 0 0.4rem 0;
            color: #0F172A !important;
        }
        .empty-state p {
            margin: 0;
            color: #64748B !important;
            font-size: 0.92rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# 2. Persistent SQLite History & Quiz Progress
# --------------------------------------------------

def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS qa_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                route TEXT NOT NULL,
                language TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS quiz_scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT NOT NULL,
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def save_qa_turn(question: str, answer: str, route: str, language: str) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO qa_history (question, answer, route, language, created_at) VALUES (?, ?, ?, ?, ?)",
            (question, answer, route, language, datetime.now().strftime("%Y-%m-%d %H:%M")),
        )


def load_qa_history(limit: int = 20) -> list[dict]:
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT question, answer, route, language, created_at FROM qa_history ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [
        {"question": r[0], "answer": r[1], "route": r[2], "language": r[3], "created_at": r[4]}
        for r in reversed(rows)
    ]


def save_quiz_score(topic: str, score: int, total: int) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO quiz_scores (topic, score, total, created_at) VALUES (?, ?, ?, ?)",
            (topic, score, total, datetime.now().strftime("%Y-%m-%d %H:%M")),
        )


def get_quiz_stats() -> tuple[int, str]:
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute("SELECT score, total FROM quiz_scores").fetchall()
    if not rows:
        return 0, "—"
    total_score = sum(r[0] for r in rows)
    total_possible = sum(r[1] for r in rows)
    pct = round((total_score / total_possible) * 100) if total_possible else 0
    return len(rows), f"{pct}%"


def clear_all_db_history() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM qa_history")
        conn.execute("DELETE FROM quiz_scores")


init_db()


# --------------------------------------------------
# 3. Sweet & Real Neural Voices, Languages & Modes
# --------------------------------------------------

LANGUAGE_CONFIG = {
    "English (US)": {
        "whisper_lang": "en",
        "gtts_lang": "en",
        "voices": {
            "Emma — Crystal Clear & Sweet (Female)": "en-US-EmmaNeural",
            "Ava — Warm & Natural (Female)": "en-US-AvaNeural",
            "Aria — Crisp Studio (Female)": "en-US-AriaNeural",
            "Andrew — Clear & Friendly (Male)": "en-US-AndrewNeural",
        },
    },
    "English (India)": {
        "whisper_lang": "en",
        "gtts_lang": "en",
        "voices": {
            "Neerja — Crystal Clear (Female)": "en-IN-NeerjaNeural",
            "Neerja — Expressive (Female)": "en-IN-NeerjaExpressiveNeural",
            "Prabhat — Clear (Male)": "en-IN-PrabhatNeural",
        },
    },
    "Hindi": {
        "whisper_lang": "hi",
        "gtts_lang": "hi",
        "voices": {
            "Swara — Sweet & Natural (Female)": "hi-IN-SwaraNeural",
            "Madhur — Warm (Male)": "hi-IN-MadhurNeural",
        },
    },
    "Spanish": {
        "whisper_lang": "es",
        "gtts_lang": "es",
        "voices": {
            "Elvira — Warm (Female)": "es-ES-ElviraNeural",
            "Alvaro — Friendly (Male)": "es-ES-AlvaroNeural",
        },
    },
    "French": {
        "whisper_lang": "fr",
        "gtts_lang": "fr",
        "voices": {
            "Denise — Sweet & Clear (Female)": "fr-FR-DeniseNeural",
            "Henri — Warm (Male)": "fr-FR-HenriNeural",
        },
    },
}

SPEED_OPTIONS = {
    "0.90x (Gentle)": "-10%",
    "1.0x (Natural)": "+0%",
    "1.10x (Brisk)": "+10%",
    "1.25x (Fast)": "+25%",
}

TUTOR_MODES = {
    "Beginner (Simple)": "Explain in simple language for a beginner using short sentences and a relatable example.",
    "Explain Like I'm 10": "Explain as if talking to a curious 10-year-old using fun everyday analogies and simple words.",
    "Exam / Interview Prep": "Give a crisp, structured explanation with key definitions, bullet points, and common exam/interview takeaways.",
    "Socratic Tutor": "Give a clear short overview, then ask 1-2 guiding questions to help the learner think deeper.",
}

SAMPLE_QUESTIONS = [
    "What is LangGraph and why is it useful?",
    "Explain Artificial Intelligence with a simple example.",
    "Summarize the main points of my uploaded files.",
]


# --------------------------------------------------
# 4. Multi-File Indexing (PDF, TXT, MD) & Web Search
# --------------------------------------------------

def _ensure_package(import_name: str, pip_name: str):
    """Import a package, installing it on-demand once if missing."""
    try:
        return __import__(import_name)
    except ImportError:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--quiet", pip_name]
        )
        return __import__(import_name)


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]{2,}", text.lower())


def index_uploaded_files(uploaded_files) -> tuple[list[dict], list[dict]]:
    """Index multiple PDF, TXT, or MD files into page/source-tagged chunks."""
    chunks: list[dict] = []
    file_summaries: list[dict] = []
    chunk_size = 800
    overlap = 150

    for f in uploaded_files:
        raw_bytes = f.getvalue()
        ext = os.path.splitext(f.name)[1].lower()
        pages_text: list[tuple[int, str]] = []

        if ext == ".pdf":
            pypdf_mod = _ensure_package("pypdf", "pypdf")
            reader = pypdf_mod.PdfReader(BytesIO(raw_bytes))
            for idx, page in enumerate(reader.pages, start=1):
                txt = (page.extract_text() or "").strip()
                if txt:
                    pages_text.append((idx, txt))
            num_pages = len(reader.pages)
        else:
            txt = raw_bytes.decode("utf-8", errors="ignore").strip()
            if txt:
                pages_text.append((1, txt))
            num_pages = 1

        file_chunk_count = 0
        for page_num, txt in pages_text:
            clean_text = re.sub(r"\s+", " ", txt)
            start = 0
            while start < len(clean_text):
                end = start + chunk_size
                snippet = clean_text[start:end].strip()
                if snippet:
                    chunks.append({
                        "file": f.name,
                        "page": page_num,
                        "text": snippet,
                        "tokens": Counter(_tokenize(snippet)),
                    })
                    file_chunk_count += 1
                if end >= len(clean_text):
                    break
                start += chunk_size - overlap

        file_summaries.append({
            "name": f.name,
            "pages": num_pages,
            "chunks": file_chunk_count,
        })

    return file_summaries, chunks


def retrieve_doc_chunks(question: str, chunks: list[dict], top_k: int = 4) -> tuple[list[dict], float]:
    """Rank chunks by TF-IDF keyword overlap; returns (chunks, top_score)."""
    if not chunks:
        return [], 0.0

    q_tokens = set(_tokenize(question))
    if not q_tokens:
        return chunks[:top_k], 0.0

    num_docs = len(chunks)
    doc_freq = {
        term: sum(1 for c in chunks if term in c["tokens"])
        for term in q_tokens
    }

    scored = []
    for chunk in chunks:
        score = 0.0
        for term in q_tokens:
            tf = chunk["tokens"].get(term, 0)
            if tf > 0:
                idf = math.log((num_docs + 1) / (doc_freq[term] + 1)) + 1.0
                score += tf * idf
        scored.append((score, chunk))

    scored.sort(key=lambda item: item[0], reverse=True)
    top_score = scored[0][0]
    if top_score == 0.0:
        return chunks[:top_k], 0.0
    return [item[1] for item in scored[:top_k] if item[0] > 0], top_score


def live_web_search(query: str, max_results: int = 3) -> list[dict]:
    """Lightweight DuckDuckGo HTML search with zero extra dependencies."""
    try:
        url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote_plus(query)
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        )
        with urllib.request.urlopen(req, timeout=3) as resp:
            body = resp.read().decode("utf-8", errors="ignore")

        snippets = re.findall(
            r'class="result__snippet"[^>]*>(.*?)</a>',
            body,
            flags=re.DOTALL
        )
        titles = re.findall(
            r'class="result__a"[^>]*>(.*?)</a>',
            body,
            flags=re.DOTALL
        )
        results = []
        for title, snip in zip(titles[:max_results], snippets[:max_results]):
            clean_t = html.unescape(re.sub(r"<[^>]+>", "", title)).strip()
            clean_s = html.unescape(re.sub(r"<[^>]+>", "", snip)).strip()
            if clean_s:
                results.append({"title": clean_t, "snippet": clean_s})
        return results
    except Exception:
        return []


# --------------------------------------------------
# 5. Real & Sweet Neural Speech Synthesis (auto-installs edge-tts)
# --------------------------------------------------

def _clean_text_for_speech(text: str) -> str:
    """Format text with natural pauses and strip markdown so speech is crystal clear."""
    cleaned = re.sub(r"https?://\S+", "", text)
    cleaned = re.sub(r"[`*_#>]+", " ", cleaned)
    cleaned = re.sub(r"^\s*[-•\d+\.]+\s+", "", cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r"\n+", ". ", cleaned)
    cleaned = re.sub(r"\.\s*\.", ".", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


async def _edge_tts_bytes(edge_mod, text: str, voice_id: str, rate: str) -> bytes:
    communicate = edge_mod.Communicate(text=text, voice=voice_id, rate=rate)
    audio_chunks = []
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_chunks.append(chunk["data"])
    return b"".join(audio_chunks)


def _run_async(coro):
    """Run an async coroutine safely even inside an active event loop."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(asyncio.run, coro).result()


def synthesize_speech(text: str, voice_id: str, rate: str, gtts_lang: str) -> tuple[bytes, str]:
    """Generate sweet, natural neural MP3 speech via edge-tts (auto-installed if missing)."""
    speech_text = _clean_text_for_speech(text)
    try:
        edge_mod = _ensure_package("edge_tts", "edge-tts")
        audio_data = _run_async(_edge_tts_bytes(edge_mod, speech_text, voice_id, rate))
        if audio_data:
            return audio_data, "Sweet Neural Voice"
    except Exception:
        pass

    audio_buffer = BytesIO()
    tts = gTTS(text=speech_text, lang=gtts_lang, slow=(rate == "-10%"))
    tts.write_to_fp(audio_buffer)
    return audio_buffer.getvalue(), "Standard Voice (gTTS)"


# --------------------------------------------------
# 6. Multi-Node Agentic LangGraph (Router -> Context -> Answer)
# --------------------------------------------------

class AgentState(TypedDict):
    question: str
    language: str
    mode_instruction: str
    has_docs: bool
    doc_score: float
    doc_context: str
    web_context: str
    history: str
    route: str
    answer: str


def router_node(state: AgentState) -> AgentState:
    q_lower = state["question"].lower()
    doc_keywords = ("pdf", "document", "file", "notes", "page", "summarize", "uploaded")
    web_keywords = ("latest", "today", "news", "current", "recent", "2025", "2026", "weather", "price")

    if state["has_docs"] and (any(k in q_lower for k in doc_keywords) or state["doc_score"] > 0.5):
        route = "pdf_rag"
    elif any(k in q_lower for k in web_keywords):
        route = "web_search"
    elif state["has_docs"]:
        route = "pdf_rag"
    else:
        route = "tutor"

    return {**state, "route": route}


def route_decision(state: AgentState) -> Literal["pdf_rag", "web_search", "tutor"]:
    return state["route"]  # type: ignore[return-value]


def pdf_rag_node(state: AgentState) -> AgentState:
    return state


def web_search_node(state: AgentState) -> AgentState:
    results = live_web_search(state["question"], max_results=3)
    formatted = "\n".join(f"- {r['title']}: {r['snippet']}" for r in results)
    return {**state, "web_context": formatted}


def tutor_node(state: AgentState) -> AgentState:
    return state


def _invoke_groq_with_fallback(prompt: str, temperature: float = 0) -> str:
    """Invoke Groq using the fast 20B model with low reasoning effort for immediate replies."""
    last_err = None
    for model_name in ("openai/gpt-oss-20b", "openai/gpt-oss-120b"):
        try:
            llm = ChatGroq(
                model=model_name,
                temperature=temperature,
                max_tokens=320,
                reasoning_effort="low",
            )
            return llm.invoke(prompt).content
        except TypeError:
            try:
                llm = ChatGroq(
                    model=model_name,
                    temperature=temperature,
                    max_tokens=320,
                )
                return llm.invoke(prompt).content
            except Exception as err:
                last_err = err
        except Exception as err:
            last_err = err
    raise last_err


def answer_node(state: AgentState) -> AgentState:
    prompt_parts = [
        "You are Komal AI Studio, a warm, friendly, and fast AI tutor.",
        f"Respond in {state['language']}.",
        "Keep your answer clear and concise (3 to 5 short sentences plus one quick example) so it is fast to read and listen to.",
        state["mode_instruction"],
    ]

    if state["history"]:
        prompt_parts.append(f"\nRecent conversation:\n{state['history']}")

    if state["route"] == "pdf_rag" and state["doc_context"]:
        prompt_parts.append(
            "\nUse the following uploaded document excerpts to answer accurately. "
            "Mention the file name and page numbers when relevant:\n"
            f"{state['doc_context']}"
        )
    elif state["route"] == "web_search" and state["web_context"]:
        prompt_parts.append(
            "\nUse these live web search results to answer accurately:\n"
            f"{state['web_context']}"
        )

    prompt_parts.append(f"\nCurrent question: {state['question']}")
    answer_text = _invoke_groq_with_fallback("\n".join(prompt_parts), temperature=0)
    return {**state, "answer": answer_text}


graph_builder = StateGraph(AgentState)
graph_builder.add_node("router", router_node)
graph_builder.add_node("pdf_rag", pdf_rag_node)
graph_builder.add_node("web_search", web_search_node)
graph_builder.add_node("tutor", tutor_node)
graph_builder.add_node("generate_answer", answer_node)

graph_builder.add_edge(START, "router")
graph_builder.add_conditional_edges(
    "router",
    route_decision,
    {
        "pdf_rag": "pdf_rag",
        "web_search": "web_search",
        "tutor": "tutor",
    },
)
graph_builder.add_edge("pdf_rag", "generate_answer")
graph_builder.add_edge("web_search", "generate_answer")
graph_builder.add_edge("tutor", "generate_answer")
graph_builder.add_edge("generate_answer", END)
tutor_graph = graph_builder.compile()


ROUTE_LABELS = {
    "pdf_rag": "📄 Answered from Study Docs",
    "web_search": "🌐 Answered with Live Web Search",
    "tutor": "🧠 Answered by AI Tutor",
}


def render_live_workflow_svg(active_route: str | None = None) -> str:
    """Render the multi-node LangGraph workflow SVG, highlighting the executed route."""
    def _style(route_name: str):
        if active_route is None:
            return "#EFF6FF", "#2563EB", "#1E3A8A", "#2563EB", "1.8"
        if active_route == route_name:
            return "#DBEAFE", "#1D4ED8", "#1E3A8A", "#1D4ED8", "2.8"
        return "#F8FAFC", "#CBD5E1", "#94A3B8", "#CBD5E1", "1.2"

    p_fill, p_stroke, p_text, p_edge, p_w = _style("pdf_rag")
    w_fill, w_stroke, w_text, w_edge, w_w = _style("web_search")
    t_fill, t_stroke, t_text, t_edge, t_w = _style("tutor")

    return f"""
    <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:12px; padding:12px; font-family:sans-serif;">
    <svg viewBox="0 0 760 235" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#FFFFFF;">
        <defs>
            <marker id="lwf-on" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
                <path d="M 0 1 L 10 5 L 0 9 z" fill="#1D4ED8"/>
            </marker>
            <marker id="lwf-off" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
                <path d="M 0 1 L 10 5 L 0 9 z" fill="#CBD5E1"/>
            </marker>
        </defs>

        <rect x="16" y="92" width="90" height="50" rx="25" fill="#ECFDF5" stroke="#059669" stroke-width="2"/>
        <text x="61" y="121" text-anchor="middle" font-size="12" font-weight="bold" fill="#065F46">START</text>

        <line x1="106" y1="117" x2="142" y2="117" stroke="#1D4ED8" stroke-width="2.4" marker-end="url(#lwf-on)"/>

        <rect x="144" y="89" width="120" height="56" rx="10" fill="#DBEAFE" stroke="#1D4ED8" stroke-width="2"/>
        <text x="204" y="113" text-anchor="middle" font-size="12" font-weight="bold" fill="#1E3A8A">router</text>
        <text x="204" y="130" text-anchor="middle" font-size="10.5" fill="#1E40AF">Intent &amp; Docs</text>

        <path d="M 264 102 L 300 40 L 325 40" fill="none" stroke="{p_edge}" stroke-width="{p_w}" marker-end="url(#{'lwf-on' if active_route in (None, 'pdf_rag') else 'lwf-off'})"/>
        <line x1="264" y1="117" x2="325" y2="117" stroke="{w_edge}" stroke-width="{w_w}" marker-end="url(#{'lwf-on' if active_route in (None, 'web_search') else 'lwf-off'})"/>
        <path d="M 264 132 L 300 195 L 325 195" fill="none" stroke="{t_edge}" stroke-width="{t_w}" marker-end="url(#{'lwf-on' if active_route in (None, 'tutor') else 'lwf-off'})"/>

        <rect x="327" y="16" width="135" height="48" rx="10" fill="{p_fill}" stroke="{p_stroke}" stroke-width="{p_w}"/>
        <text x="394" y="38" text-anchor="middle" font-size="11.5" font-weight="bold" fill="{p_text}">pdf_rag</text>
        <text x="394" y="53" text-anchor="middle" font-size="10" fill="{p_text}">PDF / TXT / MD</text>

        <rect x="327" y="93" width="135" height="48" rx="10" fill="{w_fill}" stroke="{w_stroke}" stroke-width="{w_w}"/>
        <text x="394" y="115" text-anchor="middle" font-size="11.5" font-weight="bold" fill="{w_text}">web_search</text>
        <text x="394" y="130" text-anchor="middle" font-size="10" fill="{w_text}">Online Mode (Live)</text>

        <rect x="327" y="171" width="135" height="48" rx="10" fill="{t_fill}" stroke="{t_stroke}" stroke-width="{t_w}"/>
        <text x="394" y="193" text-anchor="middle" font-size="11.5" font-weight="bold" fill="{t_text}">tutor</text>
        <text x="394" y="208" text-anchor="middle" font-size="10" fill="{t_text}">4 Teaching Styles</text>

        <path d="M 462 40 L 495 102 L 518 102" fill="none" stroke="{p_edge}" stroke-width="{p_w}" marker-end="url(#{'lwf-on' if active_route in (None, 'pdf_rag') else 'lwf-off'})"/>
        <line x1="462" y1="117" x2="518" y2="117" stroke="{w_edge}" stroke-width="{w_w}" marker-end="url(#{'lwf-on' if active_route in (None, 'web_search') else 'lwf-off'})"/>
        <path d="M 462 195 L 495 132 L 518 132" fill="none" stroke="{t_edge}" stroke-width="{t_w}" marker-end="url(#{'lwf-on' if active_route in (None, 'tutor') else 'lwf-off'})"/>

        <rect x="520" y="89" width="130" height="56" rx="10" fill="#DBEAFE" stroke="#1D4ED8" stroke-width="2"/>
        <text x="585" y="113" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#1E3A8A">generate_answer</text>
        <text x="585" y="130" text-anchor="middle" font-size="10" fill="#1E40AF">Groq 20B + SQLite</text>

        <line x1="650" y1="117" x2="678" y2="117" stroke="#1D4ED8" stroke-width="2.4" marker-end="url(#lwf-on)"/>

        <rect x="680" y="92" width="66" height="50" rx="25" fill="#FEF2F2" stroke="#DC2626" stroke-width="2"/>
        <text x="713" y="121" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#991B1B">END</text>
    </svg>
    </div>
    """


def run_tutor_pipeline(
    question_text: str,
    language_name: str,
    mode_name: str,
    voice_id: str,
    rate: str,
    gtts_lang: str,
    forced_route: str = "auto",
) -> None:
    """Run multi-node LangGraph, record live trace, persist to SQLite, and synthesize voice."""
    t0 = time.perf_counter()
    doc_chunks = st.session_state.get("doc_chunks", [])
    matched_chunks, doc_score = retrieve_doc_chunks(question_text, doc_chunks, top_k=4)
    doc_context = "\n\n".join(
        f"[{c['file']} — Page {c['page']}] {c['text']}" for c in matched_chunks
    )
    t_retrieve = int((time.perf_counter() - t0) * 1000)

    history_rows = load_qa_history(limit=3)
    history_str = "\n".join(
        f"User: {turn['question']}\nKomal AI: {turn['answer']}"
        for turn in history_rows
    )

    state_input: AgentState = {
        "question": question_text,
        "language": language_name,
        "mode_instruction": TUTOR_MODES[mode_name],
        "has_docs": bool(doc_chunks),
        "doc_score": doc_score,
        "doc_context": doc_context,
        "web_context": "",
        "history": history_str,
        "route": "tutor",
        "answer": "",
    }

    t1 = time.perf_counter()
    with st.spinner("Thinking..."):
        if forced_route in ("pdf_rag", "web_search", "tutor"):
            state_input["route"] = forced_route
            if forced_route == "web_search":
                state_input = web_search_node(state_input)
            result = answer_node(state_input)
        else:
            result = tutor_graph.invoke(state_input)
    t_graph = int((time.perf_counter() - t1) * 1000)

    explanation = result["answer"]
    route_used = result["route"]

    save_qa_turn(question_text, explanation, route_used, language_name)

    st.session_state["last_question"] = question_text
    st.session_state["last_language"] = language_name
    st.session_state["last_mode"] = mode_name
    st.session_state["last_route"] = route_used
    st.session_state["explanation"] = explanation
    st.session_state["matched_sources"] = matched_chunks if route_used == "pdf_rag" else []
    st.session_state["audio_origin"] = "workflow" if forced_route != "auto" or st.session_state.get("_in_workflow_run") else "studio"
    st.session_state.pop("mindmap_data", None)

    t2 = time.perf_counter()
    with st.spinner("Generating clear voice..."):
        audio_bytes, voice_engine = synthesize_speech(
            text=explanation,
            voice_id=voice_id,
            rate=rate,
            gtts_lang=gtts_lang,
        )
        st.session_state["speech_audio"] = audio_bytes
        st.session_state["voice_engine"] = voice_engine
    t_tts = int((time.perf_counter() - t2) * 1000)

    st.session_state["last_trace"] = {
        "question": question_text,
        "route": route_used,
        "mode": mode_name,
        "steps": [
            {"node": "1. START", "status": "Done", "ms": 1, "detail": f"Received question ({len(question_text)} chars) in {mode_name} mode."},
            {"node": "2. router_node", "status": "Done", "ms": t_retrieve, "detail": f"Selected route '{route_used}' (docs_loaded={bool(doc_chunks)}, score={doc_score:.2f})."},
            {"node": f"3. {route_used}", "status": "Done", "ms": t_retrieve, "detail": f"Prepared {len(matched_chunks)} doc chunks" if route_used == "pdf_rag" else ("Fetched live web snippets" if route_used == "web_search" else "Applied Tutor Mode prompt")},
            {"node": "4. generate_answer", "status": "Done", "ms": t_graph, "detail": f"ChatGroq generated {len(explanation)} chars and saved to SQLite."},
            {"node": "5. Neural Voice & END", "status": "Done", "ms": t_tts, "detail": f"{voice_engine} synthesized {len(audio_bytes) // 1024} KB MP3."},
        ],
    }


def generate_study_kit(topic_or_context: str, language_name: str) -> dict:
    """Generate 3 MCQs and 4 flashcards as JSON using ChatGroq."""
    prompt = (
        f"Create a study kit in {language_name} based on this content:\n"
        f"{topic_or_context[:4000]}\n\n"
        "Return ONLY valid JSON (no markdown fences) with this exact structure:\n"
        "{\n"
        '  "quiz": [\n'
        '    {"question": "...", "options": ["A", "B", "C", "D"], "answer_index": 0, "explanation": "..."}\n'
        "  ],\n"
        '  "flashcards": [\n'
        '    {"front": "...", "back": "..."}\n'
        "  ]\n"
        "}\n"
        "Include 3 quiz questions (4 options each) and 4 flashcards."
    )
    raw = _invoke_groq_with_fallback(prompt, temperature=0.2).strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.IGNORECASE | re.DOTALL).strip()
    return json.loads(cleaned)


def generate_mindmap_data(topic: str, explanation: str, language_name: str) -> dict:
    """Generate a 4-branch concept mind map JSON for SVG rendering."""
    prompt = (
        f"Summarize this explanation into a 4-branch concept mind map in {language_name}.\n"
        f"Topic: {topic}\nExplanation: {explanation[:2000]}\n\n"
        "Return ONLY valid JSON (no markdown fences):\n"
        '{"center": "Short Topic (max 24 chars)", "branches": ['
        '{"title": "Branch 1 (max 22 chars)", "note": "Short note (max 42 chars)"},'
        '{"title": "Branch 2", "note": "Short note"},'
        '{"title": "Branch 3", "note": "Short note"},'
        '{"title": "Branch 4", "note": "Short note"}'
        "]}"
    )
    raw = _invoke_groq_with_fallback(prompt, temperature=0.2).strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.IGNORECASE | re.DOTALL).strip()
    return json.loads(cleaned)


def render_mindmap_svg(mm: dict) -> str:
    """Render a pure-white 4-branch concept mind map SVG."""
    center = html.escape(str(mm.get("center", "Topic"))[:26])
    branches = mm.get("branches", [])[:4]
    while len(branches) < 4:
        branches.append({"title": "Key Idea", "note": "Important detail"})

    positions = [
        (30, 25, 230, 58, 300, 120),
        (500, 25, 500, 58, 460, 120),
        (30, 185, 230, 218, 300, 140),
        (500, 185, 500, 218, 460, 140),
    ]
    colors = [
        ("#EFF6FF", "#2563EB", "#1E3A8A"),
        ("#ECFDF5", "#059669", "#065F46"),
        ("#FEF3C7", "#D97706", "#92400E"),
        ("#F5F3FF", "#7C3AED", "#5B21B6"),
    ]

    lines_svg = []
    boxes_svg = []
    for idx, b in enumerate(branches):
        bx, by, lx1, ly1, lx2, ly2 = positions[idx]
        fill, stroke, text_col = colors[idx]
        title = html.escape(str(b.get("title", ""))[:24])
        note = html.escape(str(b.get("note", ""))[:40])
        lines_svg.append(
            f'<line x1="{lx1}" y1="{ly1}" x2="{lx2}" y2="{ly2}" stroke="{stroke}" stroke-width="2" stroke-dasharray="4 3"/>'
        )
        boxes_svg.append(
            f'<rect x="{bx}" y="{by}" width="230" height="66" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
            f'<text x="{bx + 115}" y="{by + 27}" text-anchor="middle" font-size="12" font-weight="bold" fill="{text_col}">{title}</text>'
            f'<text x="{bx + 115}" y="{by + 48}" text-anchor="middle" font-size="10.5" fill="#334155">{note}</text>'
        )

    return (
        '<div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:12px; padding:10px; font-family:sans-serif;">'
        '<svg viewBox="0 0 760 275" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#FFFFFF;">'
        + "".join(lines_svg)
        + '<rect x="295" y="96" width="170" height="68" rx="34" fill="#2563EB" stroke="#1D4ED8" stroke-width="2"/>'
        + f'<text x="380" y="135" text-anchor="middle" font-size="13" font-weight="bold" fill="#FFFFFF">{center}</text>'
        + "".join(boxes_svg)
        + "</svg></div>"
    )


def handle_files_upload(uploaded_files) -> None:
    """Index uploaded PDF/TXT/MD files into session_state when changed."""
    if not uploaded_files:
        return
    sig_hash = hashlib.sha256(
        b"".join(f.name.encode() + f.getvalue() for f in uploaded_files)
    ).hexdigest()
    if st.session_state.get("docs_hash") != sig_hash:
        try:
            with st.spinner("Reading & indexing your study files..."):
                summaries, chunks = index_uploaded_files(uploaded_files)
            st.session_state["docs_hash"] = sig_hash
            st.session_state["doc_summaries"] = summaries
            st.session_state["doc_chunks"] = chunks
        except Exception as err:
            st.error(f"Could not read uploaded files: {err}")


# --------------------------------------------------
# 7. Sidebar Controls
# --------------------------------------------------

with st.sidebar:
    st.markdown("### 🎯 Tutor Mode")
    selected_mode = st.selectbox(
        "Teaching Style",
        options=list(TUTOR_MODES.keys()),
        index=0
    )

    st.markdown("### 🎙️ Sweet Voice & Language")
    selected_language = st.selectbox(
        "Language",
        options=list(LANGUAGE_CONFIG.keys()),
        index=0
    )
    lang_cfg = LANGUAGE_CONFIG[selected_language]

    selected_voice_label = st.selectbox(
        "Neural Voice",
        options=list(lang_cfg["voices"].keys()),
        index=0
    )
    selected_voice_id = lang_cfg["voices"][selected_voice_label]

    selected_speed_label = st.selectbox(
        "Speech Speed",
        options=list(SPEED_OPTIONS.keys()),
        index=1
    )
    selected_rate = SPEED_OPTIONS[selected_speed_label]

    auto_ask = st.checkbox(
        "Hands-free mode (auto-answer & speak after recording)",
        value=True
    )

    st.divider()
    if st.button("🗑️ Reset Saved Study History", use_container_width=True):
        clear_all_db_history()
        for key in ["explanation", "speech_audio", "last_question", "matched_sources", "mindmap_data"]:
            st.session_state.pop(key, None)
        st.rerun()


# --------------------------------------------------
# 8. Top Header, KPI Strip & Tabs
# --------------------------------------------------

st.markdown(
    """
    <div class="learnova-header">
        <div class="learnova-brand">
            <div class="learnova-logo">
                <svg width="28" height="28" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M12 2L14.4 7.6L20 10L14.4 12.4L12 18L9.6 12.4L4 10L9.6 7.6L12 2Z" fill="#FFFFFF"/>
                    <circle cx="18.5" cy="17.5" r="2" fill="#BFDBFE"/>
                    <circle cx="5.5" cy="17.5" r="1.5" fill="#BFDBFE"/>
                </svg>
            </div>
            <div>
                <h1 class="learnova-title">Komal AI Studio</h1>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Interactive feature action bar (clickable buttons)
b_col1, b_col2, b_col3, b_col4 = st.columns(4)
with b_col1:
    if st.button("🎙️ Whisper STT", use_container_width=True, help="How to use voice input"):
        st.info("Click **🎙️ Start recording** in the Tutor Studio below, speak your question, then click **⏹️ Stop recording**.")
with b_col2:
    if st.button("📄 Multi-Doc RAG", use_container_width=True, help="Query your uploaded PDFs/notes"):
        if st.session_state.get("doc_chunks"):
            st.session_state["question_input"] = "Summarize the main points of my uploaded files."
            st.session_state["trigger_sample"] = True
            st.rerun()
        else:
            st.info("Upload one or more PDF, TXT, or MD files in the **📄 Upload Study Files** box on the left!")
with b_col3:
    if st.button("🌐 Smart Router", use_container_width=True, help="Test live web search routing"):
        st.session_state["question_input"] = "What are the latest AI breakthroughs?"
        st.session_state["trigger_sample"] = True
        st.rerun()
with b_col4:
    if st.button("🔊 Sweet Neural Voice", use_container_width=True, help="Hear a live sample of the selected voice"):
        try:
            with st.spinner("Playing voice sample..."):
                sample_audio, sample_engine = synthesize_speech(
                    text="Hello! I am Komal AI Studio. Ask me any question by voice or text, and I will answer in seconds.",
                    voice_id=selected_voice_id,
                    rate=selected_rate,
                    gtts_lang=lang_cfg["gtts_lang"],
                )
            st.session_state["speech_audio"] = sample_audio
            st.session_state["voice_engine"] = sample_engine
            st.session_state["last_question"] = "Voice Preview"
            st.session_state["last_language"] = selected_language
            st.session_state["last_mode"] = selected_mode
            st.session_state["last_route"] = "tutor"
            st.session_state["explanation"] = (
                f"Voice preview played using **{selected_voice_label}** ({sample_engine}). "
                "Ask any question on the left to hear full explanations!"
            )
            st.rerun()
        except Exception as err:
            st.error(f"Could not play voice preview: {err}")

doc_summaries = st.session_state.get("doc_summaries", [])
doc_status = (
    f"{len(doc_summaries)} file(s)"
    if doc_summaries
    else "No files"
)
saved_history = load_qa_history(limit=50)
quiz_count, quiz_avg = get_quiz_stats()

st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">Tutor Mode</div>
            <div class="kpi-value">{selected_mode}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Study Files</div>
            <div class="kpi-value">{doc_status}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Saved Questions</div>
            <div class="kpi-value">{len(saved_history)}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Quiz Accuracy</div>
            <div class="kpi-value">{quiz_avg} ({quiz_count} taken)</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

SVG_STRUCTURE = """
<svg viewBox="0 0 760 215" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#FFFFFF; font-family:sans-serif;">
    <rect x="20" y="18" width="175" height="44" rx="10" fill="#EFF6FF" stroke="#2563EB" stroke-width="1.6"/>
    <text x="107" y="45" text-anchor="middle" font-size="12.5" font-weight="bold" fill="#1E3A8A">📁 04 LangChain/</text>

    <line x1="107" y1="62" x2="107" y2="182" stroke="#94A3B8" stroke-width="1.6"/>
    <line x1="107" y1="95" x2="145" y2="95" stroke="#94A3B8" stroke-width="1.6"/>
    <line x1="107" y1="138" x2="145" y2="138" stroke="#94A3B8" stroke-width="1.6"/>
    <line x1="107" y1="182" x2="145" y2="182" stroke="#94A3B8" stroke-width="1.6"/>

    <rect x="145" y="74" width="275" height="40" rx="8" fill="#F8FAFC" stroke="#CBD5E1"/>
    <text x="282" y="99" text-anchor="middle" font-size="11.5" fill="#0F172A">app.py (Web Studio, LangGraph, PPT)</text>

    <rect x="145" y="118" width="275" height="40" rx="8" fill="#F8FAFC" stroke="#CBD5E1"/>
    <text x="282" y="143" text-anchor="middle" font-size="11.5" fill="#0F172A">setup.bat / run.bat (1-Click Launch)</text>

    <rect x="145" y="162" width="275" height="40" rx="8" fill="#F8FAFC" stroke="#CBD5E1"/>
    <text x="282" y="187" text-anchor="middle" font-size="11.5" fill="#0F172A">main.py &amp; requirements.txt</text>

    <rect x="455" y="74" width="280" height="40" rx="8" fill="#ECFDF5" stroke="#A7F3D0"/>
    <text x="595" y="99" text-anchor="middle" font-size="11.5" fill="#065F46">.streamlit/config.toml (White Theme)</text>

    <rect x="455" y="118" width="280" height="40" rx="8" fill="#ECFDF5" stroke="#A7F3D0"/>
    <text x="595" y="143" text-anchor="middle" font-size="11.5" fill="#065F46">learnova_study.db (SQLite History)</text>

    <rect x="455" y="162" width="280" height="40" rx="8" fill="#FEF3C7" stroke="#FCD34D"/>
    <text x="595" y="187" text-anchor="middle" font-size="11.5" fill="#92400E">.env (GROQ_API_KEY)</text>
</svg>
"""

SVG_ARCHITECTURE_ONLINE = """
<svg viewBox="0 0 760 230" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#FFFFFF; font-family:sans-serif;">
    <defs>
        <marker id="arch2-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#2563EB"/>
        </marker>
    </defs>

    <rect x="18" y="18" width="180" height="190" rx="12" fill="#EFF6FF" stroke="#2563EB" stroke-width="1.5"/>
    <text x="108" y="42" text-anchor="middle" font-size="12" font-weight="bold" fill="#1E3A8A">1. Komal AI UI</text>
    <rect x="32" y="56" width="152" height="34" rx="8" fill="#FFFFFF" stroke="#BFDBFE"/>
    <text x="108" y="77" text-anchor="middle" font-size="11" fill="#0F172A">Mic Recorder (WAV)</text>
    <rect x="32" y="100" width="152" height="34" rx="8" fill="#FFFFFF" stroke="#BFDBFE"/>
    <text x="108" y="121" text-anchor="middle" font-size="11" fill="#0F172A">PDF / TXT / MD Upload</text>
    <rect x="32" y="144" width="152" height="34" rx="8" fill="#FFFFFF" stroke="#BFDBFE"/>
    <text x="108" y="165" text-anchor="middle" font-size="11" fill="#0F172A">Quiz, Mind Map &amp; PPT</text>

    <line x1="198" y1="112" x2="228" y2="112" stroke="#2563EB" stroke-width="1.8" marker-end="url(#arch2-arrow)"/>

    <rect x="230" y="18" width="235" height="190" rx="12" fill="#ECFDF5" stroke="#059669" stroke-width="1.5"/>
    <text x="347" y="42" text-anchor="middle" font-size="12" font-weight="bold" fill="#065F46">2. LangGraph Router</text>
    <rect x="245" y="56" width="205" height="34" rx="8" fill="#FFFFFF" stroke="#A7F3D0"/>
    <text x="347" y="77" text-anchor="middle" font-size="11" fill="#0F172A">AgentState &amp; History</text>
    <rect x="245" y="100" width="205" height="34" rx="8" fill="#FFFFFF" stroke="#A7F3D0"/>
    <text x="347" y="121" text-anchor="middle" font-size="11" fill="#0F172A">PDF RAG / Web / Tutor</text>
    <rect x="245" y="144" width="205" height="34" rx="8" fill="#FFFFFF" stroke="#A7F3D0"/>
    <text x="347" y="165" text-anchor="middle" font-size="11" fill="#0F172A">Local TF-IDF + SQLite</text>

    <line x1="465" y1="112" x2="495" y2="112" stroke="#2563EB" stroke-width="1.8" marker-end="url(#arch2-arrow)"/>

    <rect x="497" y="18" width="245" height="190" rx="12" fill="#F8FAFC" stroke="#2563EB" stroke-width="1.5"/>
    <text x="619" y="42" text-anchor="middle" font-size="12" font-weight="bold" fill="#1E40AF">3. Online Mode APIs</text>
    <rect x="512" y="56" width="215" height="34" rx="8" fill="#FFFFFF" stroke="#CBD5E1"/>
    <text x="619" y="77" text-anchor="middle" font-size="11" fill="#0F172A">🌐 Groq Whisper + ChatGroq</text>
    <rect x="512" y="100" width="215" height="34" rx="8" fill="#FFFFFF" stroke="#CBD5E1"/>
    <text x="619" y="121" text-anchor="middle" font-size="11" fill="#0F172A">🌐 Edge Neural TTS (Emma)</text>
    <rect x="512" y="144" width="215" height="34" rx="8" fill="#FFFFFF" stroke="#CBD5E1"/>
    <text x="619" y="165" text-anchor="middle" font-size="11" fill="#0F172A">🌐 DuckDuckGo Live Search</text>
</svg>
"""

SVG_WORKFLOW = """
<svg viewBox="0 0 760 235" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#FFFFFF; font-family:sans-serif;">
    <defs>
        <marker id="wf-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#2563EB"/>
        </marker>
    </defs>

    <rect x="16" y="92" width="90" height="50" rx="25" fill="#ECFDF5" stroke="#059669" stroke-width="1.5"/>
    <text x="61" y="121" text-anchor="middle" font-size="12" font-weight="bold" fill="#065F46">START</text>

    <line x1="106" y1="117" x2="142" y2="117" stroke="#2563EB" stroke-width="1.8" marker-end="url(#wf-arrow)"/>

    <rect x="144" y="89" width="120" height="56" rx="10" fill="#EFF6FF" stroke="#2563EB" stroke-width="1.5"/>
    <text x="204" y="113" text-anchor="middle" font-size="12" font-weight="bold" fill="#1E3A8A">router</text>
    <text x="204" y="130" text-anchor="middle" font-size="10.5" fill="#334155">Intent &amp; Docs</text>

    <path d="M 264 102 L 300 40 L 325 40" fill="none" stroke="#2563EB" stroke-width="1.6" marker-end="url(#wf-arrow)"/>
    <line x1="264" y1="117" x2="325" y2="117" stroke="#2563EB" stroke-width="1.6" marker-end="url(#wf-arrow)"/>
    <path d="M 264 132 L 300 195 L 325 195" fill="none" stroke="#2563EB" stroke-width="1.6" marker-end="url(#wf-arrow)"/>

    <rect x="327" y="16" width="135" height="48" rx="10" fill="#F8FAFC" stroke="#64748B" stroke-width="1.5"/>
    <text x="394" y="38" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#0F172A">pdf_rag</text>
    <text x="394" y="53" text-anchor="middle" font-size="10" fill="#475569">PDF / TXT / MD</text>

    <rect x="327" y="93" width="135" height="48" rx="10" fill="#EFF6FF" stroke="#2563EB" stroke-width="1.5"/>
    <text x="394" y="115" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#1E3A8A">web_search</text>
    <text x="394" y="130" text-anchor="middle" font-size="10" fill="#334155">Online Mode (Live)</text>

    <rect x="327" y="171" width="135" height="48" rx="10" fill="#F8FAFC" stroke="#64748B" stroke-width="1.5"/>
    <text x="394" y="193" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#0F172A">tutor</text>
    <text x="394" y="208" text-anchor="middle" font-size="10" fill="#475569">4 Teaching Styles</text>

    <path d="M 462 40 L 495 102 L 518 102" fill="none" stroke="#2563EB" stroke-width="1.6" marker-end="url(#wf-arrow)"/>
    <line x1="462" y1="117" x2="518" y2="117" stroke="#2563EB" stroke-width="1.6" marker-end="url(#wf-arrow)"/>
    <path d="M 462 195 L 495 132 L 518 132" fill="none" stroke="#2563EB" stroke-width="1.6" marker-end="url(#wf-arrow)"/>

    <rect x="520" y="89" width="130" height="56" rx="10" fill="#EFF6FF" stroke="#2563EB" stroke-width="1.5"/>
    <text x="585" y="113" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#1E3A8A">generate_answer</text>
    <text x="585" y="130" text-anchor="middle" font-size="10" fill="#334155">Groq 20B + SQLite</text>

    <line x1="650" y1="117" x2="678" y2="117" stroke="#2563EB" stroke-width="1.8" marker-end="url(#wf-arrow)"/>

    <rect x="680" y="92" width="66" height="50" rx="25" fill="#FEF2F2" stroke="#DC2626" stroke-width="1.5"/>
    <text x="713" y="121" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#991B1B">END</text>
</svg>
"""

SVG_SEQUENCE = """
<svg viewBox="0 0 760 340" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#FFFFFF; font-family:sans-serif;">
    <defs>
        <marker id="sq-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#2563EB"/>
        </marker>
        <marker id="sq-ret" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#059669"/>
        </marker>
    </defs>

    <rect x="20" y="12" width="105" height="36" rx="8" fill="#EFF6FF" stroke="#2563EB" stroke-width="1.5"/>
    <text x="72" y="34" text-anchor="middle" font-size="12" font-weight="bold" fill="#1E3A8A">User</text>

    <rect x="160" y="12" width="120" height="36" rx="8" fill="#EFF6FF" stroke="#2563EB" stroke-width="1.5"/>
    <text x="220" y="34" text-anchor="middle" font-size="12" font-weight="bold" fill="#1E3A8A">Streamlit UI</text>

    <rect x="315" y="12" width="135" height="36" rx="8" fill="#ECFDF5" stroke="#059669" stroke-width="1.5"/>
    <text x="382" y="34" text-anchor="middle" font-size="12" font-weight="bold" fill="#065F46">LangGraph Router</text>

    <rect x="485" y="12" width="130" height="36" rx="8" fill="#F8FAFC" stroke="#64748B" stroke-width="1.5"/>
    <text x="550" y="34" text-anchor="middle" font-size="12" font-weight="bold" fill="#0F172A">Groq + SQLite</text>

    <rect x="645" y="12" width="95" height="36" rx="8" fill="#F8FAFC" stroke="#64748B" stroke-width="1.5"/>
    <text x="692" y="34" text-anchor="middle" font-size="12" font-weight="bold" fill="#0F172A">Emma Neural</text>

    <line x1="72" y1="48" x2="72" y2="320" stroke="#CBD5E1" stroke-dasharray="4 4" stroke-width="1.5"/>
    <line x1="220" y1="48" x2="220" y2="320" stroke="#CBD5E1" stroke-dasharray="4 4" stroke-width="1.5"/>
    <line x1="382" y1="48" x2="382" y2="320" stroke="#CBD5E1" stroke-dasharray="4 4" stroke-width="1.5"/>
    <line x1="550" y1="48" x2="550" y2="320" stroke="#CBD5E1" stroke-dasharray="4 4" stroke-width="1.5"/>
    <line x1="692" y1="48" x2="692" y2="320" stroke="#CBD5E1" stroke-dasharray="4 4" stroke-width="1.5"/>

    <line x1="72" y1="78" x2="216" y2="78" stroke="#2563EB" stroke-width="1.6" marker-end="url(#sq-arrow)"/>
    <text x="144" y="71" text-anchor="middle" font-size="11" fill="#0F172A">1. Speak / type / upload</text>

    <line x1="220" y1="114" x2="378" y2="114" stroke="#2563EB" stroke-width="1.6" marker-end="url(#sq-arrow)"/>
    <text x="300" y="107" text-anchor="middle" font-size="11" fill="#0F172A">2. Route (PDF / Online / Tutor)</text>

    <line x1="382" y1="148" x2="546" y2="148" stroke="#2563EB" stroke-width="1.6" marker-end="url(#sq-arrow)"/>
    <text x="464" y="141" text-anchor="middle" font-size="11" fill="#0F172A">3. Generate + save to SQLite</text>

    <line x1="550" y1="184" x2="224" y2="184" stroke="#059669" stroke-width="1.6" stroke-dasharray="5 3" marker-end="url(#sq-ret)"/>
    <text x="387" y="177" text-anchor="middle" font-size="11" fill="#065F46">4. Return explanation + sources</text>

    <line x1="220" y1="220" x2="688" y2="220" stroke="#2563EB" stroke-width="1.6" marker-end="url(#sq-arrow)"/>
    <text x="454" y="213" text-anchor="middle" font-size="11" fill="#0F172A">5. Synthesize clear neural MP3</text>

    <line x1="692" y1="256" x2="224" y2="256" stroke="#059669" stroke-width="1.6" stroke-dasharray="5 3" marker-end="url(#sq-ret)"/>
    <text x="458" y="249" text-anchor="middle" font-size="11" fill="#065F46">6. Return MP3 audio stream</text>

    <line x1="220" y1="296" x2="76" y2="296" stroke="#059669" stroke-width="1.6" stroke-dasharray="5 3" marker-end="url(#sq-ret)"/>
    <text x="148" y="289" text-anchor="middle" font-size="11" fill="#065F46">7. Show text, mind map &amp; auto-play</text>
</svg>
"""

tab_ask, tab_quiz, tab_workflow, tab_ppt = st.tabs([
    "🎓 Tutor Studio",
    "📝 Quiz & Flashcards",
    "⚙️ How It Works & Workflow",
    "🎞️ Live Presentation (PPT)"
])


with tab_ask:
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        st.error("Please add GROQ_API_KEY to your .env file.")
        st.stop()

    col_left, col_right = st.columns([1, 1.35], gap="large")

    with col_left:
        with st.container(border=True):
            st.subheader("📄 Upload Study Files (Optional)")
            uploaded_files = st.file_uploader(
                "Drop PDF, TXT, or Markdown files here",
                type=["pdf", "txt", "md"],
                accept_multiple_files=True,
                key="studio_docs_uploader"
            )
            handle_files_upload(uploaded_files)

            if doc_summaries:
                for info in doc_summaries:
                    st.success(f"Loaded **{info['name']}** ({info['pages']}p, {info['chunks']} chunks)")
                if st.button("Remove Files", use_container_width=True):
                    for key in ["docs_hash", "doc_summaries", "doc_chunks", "matched_sources"]:
                        st.session_state.pop(key, None)
                    st.rerun()

        with st.container(border=True):
            st.subheader("🎙️ Ask by Speaking")
            st.caption("Click Start recording, speak clearly, then click Stop recording.")

            audio = mic_recorder(
                start_prompt="🎙️ Start recording",
                stop_prompt="⏹️ Stop recording",
                format="wav",
                key="learnova_recorder"
            )

            if audio and audio.get("bytes"):
                audio_bytes = audio["bytes"]
                audio_hash = hashlib.sha256(audio_bytes).hexdigest()

                if st.session_state.get("audio_hash") != audio_hash:
                    st.session_state["audio_hash"] = audio_hash

                    if len(audio_bytes) < 1000:
                        st.warning("Recording was too short or silent. Please allow mic access and try again.")
                    else:
                        try:
                            with st.spinner("Converting your speech to text..."):
                                client = Groq(api_key=api_key)
                                transcription = client.audio.transcriptions.create(
                                    file=("question.wav", audio_bytes),
                                    model="whisper-large-v3-turbo",
                                    language=lang_cfg["whisper_lang"]
                                )

                                spoken_text = transcription.text.strip()
                                if spoken_text:
                                    st.session_state["question_input"] = spoken_text
                                    if auto_ask:
                                        run_tutor_pipeline(
                                            question_text=spoken_text,
                                            language_name=selected_language,
                                            mode_name=selected_mode,
                                            voice_id=selected_voice_id,
                                            rate=selected_rate,
                                            gtts_lang=lang_cfg["gtts_lang"],
                                        )
                                else:
                                    st.warning("Could not hear any words. Please speak closer to the mic.")
                        except Exception as error:
                            st.error(f"Could not transcribe your recording: {error}")

            st.divider()
            st.subheader("⌨️ Or Type Your Question")
            question_to_answer = st.text_input(
                "Question",
                placeholder="Example: What is LangGraph?",
                label_visibility="collapsed",
                key="question_input"
            ).strip()

            ask_clicked = st.button("✨ Ask Komal AI", type="primary", use_container_width=True)

            if ask_clicked or st.session_state.pop("trigger_sample", False):
                if not question_to_answer:
                    st.warning("Please type a question or record your voice.")
                else:
                    try:
                        run_tutor_pipeline(
                            question_text=question_to_answer,
                            language_name=selected_language,
                            mode_name=selected_mode,
                            voice_id=selected_voice_id,
                            rate=selected_rate,
                            gtts_lang=lang_cfg["gtts_lang"],
                        )
                    except Exception as error:
                        st.error(f"Something went wrong: {error}")

    with col_right:
        with st.container(border=True):
            if st.session_state.get("explanation"):
                engine_label = st.session_state.get("voice_engine", "Audio")
                last_lang = st.session_state.get("last_language", selected_language)
                last_mode = st.session_state.get("last_mode", selected_mode)
                last_route = st.session_state.get("last_route", "tutor")
                last_q = st.session_state.get("last_question", "")

                st.markdown(
                    f'<span class="route-pill">{ROUTE_LABELS.get(last_route, "🧠 AI Tutor")}</span>'
                    f'<span class="meta-pill">🎯 {last_mode}</span>'
                    f'<span class="meta-pill">🌐 {last_lang}</span>'
                    f'<span class="meta-pill">🔊 {engine_label}</span>',
                    unsafe_allow_html=True,
                )
                if last_q:
                    st.markdown(f"**Question:** {last_q}")

                if st.session_state.get("speech_audio") and st.session_state.get("audio_origin", "studio") == "studio":
                    st.markdown("#### 🔊 Spoken Explanation")
                    try:
                        st.audio(
                            st.session_state["speech_audio"],
                            format="audio/mp3",
                            autoplay=True,
                        )
                    except TypeError:
                        st.audio(
                            st.session_state["speech_audio"],
                            format="audio/mp3",
                        )

                st.markdown("#### 📘 Written Explanation")
                st.write(st.session_state["explanation"])

                action_c1, action_c2 = st.columns(2)
                with action_c1:
                    if st.button("🗺️ Generate Concept Mind Map", use_container_width=True):
                        try:
                            with st.spinner("Building visual mind map..."):
                                st.session_state["mindmap_data"] = generate_mindmap_data(
                                    last_q,
                                    st.session_state["explanation"],
                                    last_lang,
                                )
                        except Exception as err:
                            st.error(f"Could not generate mind map: {err}")
                with action_c2:
                    full_notes = "\n\n---\n\n".join(
                        f"## Q: {turn['question']}\n\n{turn['answer']}"
                        for turn in load_qa_history(limit=50)
                    )
                    st.download_button(
                        label="⬇️ Download Study Notes (.md)",
                        data=full_notes,
                        file_name="learnova_notes.md",
                        mime="text/markdown",
                        use_container_width=True,
                    )

                if st.session_state.get("mindmap_data"):
                    st.markdown("#### 🗺️ Concept Mind Map")
                    components.html(
                        render_mindmap_svg(st.session_state["mindmap_data"]),
                        height=305,
                    )

                sources = st.session_state.get("matched_sources", [])
                if sources:
                    with st.expander(f"📚 Referenced Study Excerpts ({len(sources)} chunks)"):
                        for src in sources:
                            st.markdown(f"**{src['file']} — Page {src['page']}:** {src['text']}")

                if len(saved_history) > 1:
                    st.divider()
                    st.markdown("#### 💬 Saved Study History")
                    for turn in reversed(saved_history[:-1][:5]):
                        st.markdown(
                            f"<div class='history-item'><strong>Q ({turn['created_at']}):</strong> {turn['question']}<br><br>{turn['answer']}</div>",
                            unsafe_allow_html=True,
                        )
            else:
                st.markdown(
                    """
                    <div class="empty-state">
                        <h4>👋 Welcome to Komal AI Studio</h4>
                        <p>Upload PDFs or notes on the left, click <strong>Start recording</strong> to ask by voice, or type any question. Komal AI Studio will answer in seconds in writing and a clear neural voice.</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.markdown("#### ⚡ Quick Start")
                qs1, qs2, qs3 = st.columns(3)
                with qs1:
                    if st.button("🧠 What is LangGraph?", use_container_width=True):
                        st.session_state["question_input"] = "What is LangGraph and why is it useful?"
                        st.session_state["trigger_sample"] = True
                        st.rerun()
                with qs2:
                    if st.button("🤖 Explain AI simply", use_container_width=True):
                        st.session_state["question_input"] = "Explain Artificial Intelligence with a simple example."
                        st.session_state["trigger_sample"] = True
                        st.rerun()
                with qs3:
                    if st.button("📄 Summarize my files", use_container_width=True):
                        st.session_state["question_input"] = "Summarize the main points of my uploaded files."
                        st.session_state["trigger_sample"] = True
                        st.rerun()


with tab_quiz:
    st.subheader("📝 Interactive Quiz & Flashcards")
    st.write("Test your understanding with AI-generated practice questions and flashcards from your **uploaded files** or **latest topic**.")

    source_options = []
    if st.session_state.get("doc_chunks"):
        source_options.append(f"Uploaded Files ({len(doc_summaries)} file(s))")
    if st.session_state.get("explanation"):
        source_options.append(f"Latest Topic ({st.session_state.get('last_question', 'Current')})")
    source_options.append("Custom Topic")

    q_col1, q_col2 = st.columns([1.4, 1])
    with q_col1:
        quiz_source = st.selectbox("Study Source", options=source_options)
    with q_col2:
        custom_topic = st.text_input(
            "Custom topic (if selected)",
            placeholder="Example: Python decorators",
            disabled=(quiz_source != "Custom Topic")
        )

    if st.button("✨ Generate Quiz & Flashcards", type="primary"):
        if quiz_source.startswith("Uploaded Files"):
            chunks = st.session_state.get("doc_chunks", [])[:6]
            content_for_kit = "\n".join(c["text"] for c in chunks)
            topic_label = ", ".join(d["name"] for d in doc_summaries[:2])
        elif quiz_source.startswith("Latest Topic"):
            topic_label = st.session_state.get("last_question", "Latest Topic")
            content_for_kit = (
                f"Question: {topic_label}\n"
                f"Explanation: {st.session_state.get('explanation', '')}"
            )
        else:
            topic_label = custom_topic.strip()
            content_for_kit = topic_label

        if not content_for_kit:
            st.warning("Please upload study files, ask a question first, or enter a custom topic.")
        else:
            try:
                with st.spinner("Creating quiz & flashcards..."):
                    st.session_state["study_kit"] = generate_study_kit(
                        content_for_kit,
                        selected_language
                    )
                    st.session_state["study_kit_topic"] = topic_label
                    st.session_state.pop("quiz_submitted", None)
            except Exception as err:
                st.error(f"Could not generate study kit: {err}")

    kit = st.session_state.get("study_kit")
    if kit:
        quiz_col, flash_col = st.columns([1.25, 1], gap="large")

        with quiz_col:
            with st.container(border=True):
                st.markdown("#### ✅ Practice Quiz")
                questions = kit.get("quiz", [])
                user_choices = []
                for idx, item in enumerate(questions):
                    st.markdown(f"**Q{idx + 1}. {item['question']}**")
                    choice = st.radio(
                        f"Select answer for Q{idx + 1}",
                        options=item["options"],
                        key=f"quiz_q_{idx}",
                        label_visibility="collapsed"
                    )
                    user_choices.append(choice)

                if st.button("Check My Answers", type="primary"):
                    st.session_state["quiz_submitted"] = True
                    score = sum(
                        1 for idx, item in enumerate(questions)
                        if user_choices[idx] == item["options"][item["answer_index"]]
                    )
                    save_quiz_score(
                        st.session_state.get("study_kit_topic", "Quiz"),
                        score,
                        len(questions),
                    )

                if st.session_state.get("quiz_submitted"):
                    score = 0
                    for idx, item in enumerate(questions):
                        correct_opt = item["options"][item["answer_index"]]
                        if user_choices[idx] == correct_opt:
                            score += 1
                            st.success(f"Q{idx + 1}: Correct! {item['explanation']}")
                        else:
                            st.error(f"Q{idx + 1}: Correct answer is **{correct_opt}**. {item['explanation']}")
                    st.info(f"**Final Score: {score} / {len(questions)}** (saved to progress)")

        with flash_col:
            with st.container(border=True):
                st.markdown("#### 🗂️ Study Flashcards")
                for idx, card in enumerate(kit.get("flashcards", []), start=1):
                    st.markdown(
                        f"<div class='flashcard-front'>Card {idx}: {card['front']}</div>",
                        unsafe_allow_html=True,
                    )
                    with st.expander("Reveal Answer"):
                        st.write(card["back"])


with tab_workflow:
    st.subheader("🔀 Live Working Workflow Mode")
    st.write(
        "Run any question through the **Multi-Node LangGraph** below to watch which route executes in real time "
        "(or view the trace of your latest question from Tutor Studio)."
    )

    with st.container(border=True):
        wf_c1, wf_c2, wf_c3 = st.columns([2.2, 1.2, 1])
        with wf_c1:
            wf_question = st.text_input(
                "Test Workflow Question",
                value=st.session_state.get("last_question", "What is LangGraph?"),
                key="wf_test_question",
                label_visibility="collapsed",
            ).strip()
        with wf_c2:
            wf_mode_choice = st.selectbox(
                "Route Mode",
                options=["Auto Router", "Force Online Web Search", "Force PDF RAG", "Force AI Tutor"],
                label_visibility="collapsed",
            )
        with wf_c3:
            run_wf_btn = st.button("▶️ Run Live Workflow", type="primary", use_container_width=True)

        if run_wf_btn and wf_question:
            route_map = {
                "Auto Router": "auto",
                "Force Online Web Search": "web_search",
                "Force PDF RAG": "pdf_rag",
                "Force AI Tutor": "tutor",
            }
            try:
                st.session_state["_in_workflow_run"] = True
                run_tutor_pipeline(
                    question_text=wf_question,
                    language_name=selected_language,
                    mode_name=selected_mode,
                    voice_id=selected_voice_id,
                    rate=selected_rate,
                    gtts_lang=lang_cfg["gtts_lang"],
                    forced_route=route_map[wf_mode_choice],
                )
            except Exception as err:
                st.error(f"Workflow error: {err}")
            finally:
                st.session_state.pop("_in_workflow_run", None)

        trace = st.session_state.get("last_trace")
        inspected_node = st.session_state.get("inspected_node")
        active_route = (
            inspected_node
            if inspected_node in ("pdf_rag", "web_search", "tutor")
            else (trace["route"] if trace else None)
        )
        components.html(render_live_workflow_svg(active_route), height=260)

        st.markdown("#### 🖱️ Click Any Node to Inspect & Ask About It")
        node_defs = {
            "start": {
                "label": "🟢 START",
                "title": "START — Entry Point",
                "desc": "Receives your spoken or typed question, selected Language, Tutor Mode, and any uploaded study files.",
                "prompt": "Explain how a LangGraph START node initializes state in an AI application.",
            },
            "router": {
                "label": "🔀 router",
                "title": "router — Smart Intent & Docs Router",
                "desc": "Inspects your question and checks if study files are loaded. Routes to pdf_rag (files), web_search (Online Mode), or tutor (general AI).",
                "prompt": "Explain how a LangGraph conditional router node works with an example.",
            },
            "pdf_rag": {
                "label": "📄 pdf_rag",
                "title": "pdf_rag — Multi-Doc Retrieval (PDF / TXT / MD)",
                "desc": "Splits uploaded PDF, TXT, and Markdown files into 800-character overlapping chunks and finds the top matching pages using TF-IDF.",
                "prompt": "Explain how RAG (Retrieval-Augmented Generation) works with PDF documents in simple words.",
            },
            "web_search": {
                "label": "🌐 web_search",
                "title": "web_search — Online Mode (Live Web)",
                "desc": "Fetches live web snippets from DuckDuckGo for current-event questions (latest, today, news, 2026) so answers stay up to date.",
                "prompt": "Explain how AI agents use live web search tools to answer current-event questions.",
            },
            "tutor": {
                "label": "🧠 tutor",
                "title": "tutor — 4 Adaptive Teaching Styles",
                "desc": "Applies your chosen style: Beginner (Simple), Explain Like I'm 10, Exam / Interview Prep, or Socratic Tutor.",
                "prompt": "Explain how system prompts change an AI tutor's teaching style for beginners vs exam prep.",
            },
            "generate_answer": {
                "label": "✨ generate_answer",
                "title": "generate_answer — Groq LLM + SQLite",
                "desc": "Calls ChatGroq (openai/gpt-oss-20b) with low reasoning effort for fast replies, saves the turn to SQLite, and triggers neural voice.",
                "prompt": "Explain how ChatGroq generates fast AI answers and saves chat history to SQLite.",
            },
        }

        n_cols = st.columns(len(node_defs))
        for col, (n_key, n_info) in zip(n_cols, node_defs.items()):
            with col:
                if st.button(n_info["label"], key=f"inspect_{n_key}", use_container_width=True):
                    st.session_state["inspected_node"] = n_key
                    st.rerun()

        if inspected_node and inspected_node in node_defs:
            info = node_defs[inspected_node]
            with st.container(border=True):
                st.markdown(f"**{info['title']}**")
                st.write(info["desc"])
                ic1, ic2 = st.columns([2.2, 1])
                with ic1:
                    node_custom_q = st.text_input(
                        "Ask or write about this node",
                        value=info["prompt"],
                        key=f"node_q_{inspected_node}",
                        label_visibility="collapsed",
                    ).strip()
                with ic2:
                    if st.button("🔊 Explain & Speak", key=f"speak_{inspected_node}", type="primary", use_container_width=True):
                        if node_custom_q:
                            try:
                                st.session_state["_in_workflow_run"] = True
                                st.session_state["_autoplay_wf_audio"] = True
                                run_tutor_pipeline(
                                    question_text=node_custom_q,
                                    language_name=selected_language,
                                    mode_name=selected_mode,
                                    voice_id=selected_voice_id,
                                    rate=selected_rate,
                                    gtts_lang=lang_cfg["gtts_lang"],
                                    forced_route=inspected_node if inspected_node in ("pdf_rag", "web_search", "tutor") else "tutor",
                                )
                            except Exception as err:
                                st.error(f"Error: {err}")
                            finally:
                                st.session_state.pop("_in_workflow_run", None)

        if trace:
            st.markdown(
                f'<span class="route-pill">{ROUTE_LABELS.get(trace["route"], trace["route"])}</span>'
                f'<span class="meta-pill">🎯 {trace["mode"]}</span>',
                unsafe_allow_html=True,
            )
            for step in trace["steps"]:
                st.markdown(
                    f"<div class='history-item'><strong>{step['node']}</strong> &nbsp;·&nbsp; "
                    f"<span style='color:#059669; font-weight:600;'>✅ {step['status']} ({step['ms']} ms)</span><br>"
                    f"<span style='color:#475569; font-size:0.9rem;'>{step['detail']}</span></div>",
                    unsafe_allow_html=True,
                )
            if st.session_state.get("explanation"):
                st.divider()
                if st.session_state.get("speech_audio") and st.session_state.get("audio_origin") == "workflow":
                    st.markdown("#### 🔊 Spoken Explanation")
                    should_autoplay = run_wf_btn or st.session_state.pop("_autoplay_wf_audio", False)
                    try:
                        st.audio(
                            st.session_state["speech_audio"],
                            format="audio/mp3",
                            autoplay=should_autoplay,
                        )
                    except TypeError:
                        st.audio(
                            st.session_state["speech_audio"],
                            format="audio/mp3",
                        )
                st.markdown("#### 📘 Written Explanation")
                st.write(st.session_state["explanation"])

    st.divider()
    st.markdown("### 🏗️ System Architecture & Online Mode")
    components.html(
        f'<div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:12px; padding:12px;">{SVG_ARCHITECTURE_ONLINE}</div>',
        height=265,
    )

    st.markdown("### 📁 Project Structure")
    components.html(
        f'<div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:12px; padding:12px;">{SVG_STRUCTURE}</div>',
        height=250,
    )

    st.markdown("### ⏱️ End-to-End Sequence Diagram")
    components.html(
        f'<div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:12px; padding:12px;">{SVG_SEQUENCE}</div>',
        height=375,
    )


SVG_OVERVIEW = """
<svg viewBox="0 0 760 205" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#FFFFFF; font-family:sans-serif;">
    <rect x="275" y="16" width="210" height="52" rx="26" fill="#2563EB" stroke="#1D4ED8" stroke-width="2"/>
    <text x="380" y="47" text-anchor="middle" font-size="14" font-weight="bold" fill="#FFFFFF">✨ Komal AI Studio</text>

    <line x1="320" y1="68" x2="105" y2="112" stroke="#93C5FD" stroke-width="2"/>
    <line x1="355" y1="68" x2="288" y2="112" stroke="#93C5FD" stroke-width="2"/>
    <line x1="405" y1="68" x2="472" y2="112" stroke="#93C5FD" stroke-width="2"/>
    <line x1="440" y1="68" x2="655" y2="112" stroke="#93C5FD" stroke-width="2"/>

    <rect x="20" y="114" width="170" height="68" rx="12" fill="#EFF6FF" stroke="#2563EB" stroke-width="1.5"/>
    <text x="105" y="142" text-anchor="middle" font-size="12" font-weight="bold" fill="#1E3A8A">🎙️ Voice Studio</text>
    <text x="105" y="162" text-anchor="middle" font-size="10.5" fill="#334155">Whisper + Neural TTS</text>

    <rect x="203" y="114" width="170" height="68" rx="12" fill="#ECFDF5" stroke="#059669" stroke-width="1.5"/>
    <text x="288" y="142" text-anchor="middle" font-size="12" font-weight="bold" fill="#065F46">📄 Multi-Doc RAG</text>
    <text x="288" y="162" text-anchor="middle" font-size="10.5" fill="#334155">PDF, TXT &amp; MD Citations</text>

    <rect x="387" y="114" width="170" height="68" rx="12" fill="#EFF6FF" stroke="#2563EB" stroke-width="1.5"/>
    <text x="472" y="142" text-anchor="middle" font-size="12" font-weight="bold" fill="#1E3A8A">🔀 Smart Router</text>
    <text x="472" y="162" text-anchor="middle" font-size="10.5" fill="#334155">Docs / Online / Tutor</text>

    <rect x="570" y="114" width="170" height="68" rx="12" fill="#F8FAFC" stroke="#64748B" stroke-width="1.5"/>
    <text x="655" y="142" text-anchor="middle" font-size="12" font-weight="bold" fill="#0F172A">📝 Quiz &amp; Live PPT</text>
    <text x="655" y="162" text-anchor="middle" font-size="10.5" fill="#334155">MCQs, Flashcards &amp; HTML</text>
</svg>
"""

SVG_HOW_IT_WORKS = """
<svg viewBox="0 0 760 190" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#FFFFFF; font-family:sans-serif;">
    <defs>
        <marker id="hiw-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#2563EB"/>
        </marker>
    </defs>

    <rect x="16" y="45" width="160" height="90" rx="12" fill="#EFF6FF" stroke="#2563EB" stroke-width="1.5"/>
    <text x="96" y="78" text-anchor="middle" font-size="12" font-weight="bold" fill="#1E3A8A">1. Input</text>
    <text x="96" y="98" text-anchor="middle" font-size="10.5" fill="#334155">Speak, Type, or</text>
    <text x="96" y="114" text-anchor="middle" font-size="10.5" fill="#334155">Upload PDF/TXT/MD</text>

    <line x1="176" y1="90" x2="206" y2="90" stroke="#2563EB" stroke-width="1.8" marker-end="url(#hiw-arrow)"/>

    <rect x="208" y="45" width="160" height="90" rx="12" fill="#F8FAFC" stroke="#64748B" stroke-width="1.5"/>
    <text x="288" y="78" text-anchor="middle" font-size="12" font-weight="bold" fill="#0F172A">2. Transcribe</text>
    <text x="288" y="98" text-anchor="middle" font-size="10.5" fill="#475569">Groq Whisper STT</text>
    <text x="288" y="114" text-anchor="middle" font-size="10.5" fill="#475569">WAV → Clean Text</text>

    <line x1="368" y1="90" x2="398" y2="90" stroke="#2563EB" stroke-width="1.8" marker-end="url(#hiw-arrow)"/>

    <rect x="400" y="45" width="165" height="90" rx="12" fill="#ECFDF5" stroke="#059669" stroke-width="1.5"/>
    <text x="482" y="78" text-anchor="middle" font-size="12" font-weight="bold" fill="#065F46">3. Smart Route</text>
    <text x="482" y="98" text-anchor="middle" font-size="10.5" fill="#334155">LangGraph Picks</text>
    <text x="482" y="114" text-anchor="middle" font-size="10.5" fill="#334155">Docs / Online / Tutor</text>

    <line x1="565" y1="90" x2="595" y2="90" stroke="#2563EB" stroke-width="1.8" marker-end="url(#hiw-arrow)"/>

    <rect x="597" y="45" width="147" height="90" rx="12" fill="#EFF6FF" stroke="#2563EB" stroke-width="1.5"/>
    <text x="670" y="78" text-anchor="middle" font-size="12" font-weight="bold" fill="#1E3A8A">4. Explain</text>
    <text x="670" y="98" text-anchor="middle" font-size="10.5" fill="#334155">Written + Auto-Play</text>
    <text x="670" y="114" text-anchor="middle" font-size="10.5" fill="#334155">Clear Neural Voice</text>
</svg>
"""

SVG_APIS = """
<svg viewBox="0 0 760 205" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#FFFFFF; font-family:sans-serif;">
    <rect x="20" y="22" width="168" height="160" rx="12" fill="#EFF6FF" stroke="#2563EB" stroke-width="1.5"/>
    <text x="104" y="54" text-anchor="middle" font-size="12" font-weight="bold" fill="#1E3A8A">Groq Audio API</text>
    <text x="104" y="84" text-anchor="middle" font-size="11" fill="#0F172A">whisper-large-v3</text>
    <text x="104" y="102" text-anchor="middle" font-size="11" fill="#0F172A">-turbo</text>
    <text x="104" y="138" text-anchor="middle" font-size="10" fill="#475569">Fast Multi-Language</text>
    <text x="104" y="154" text-anchor="middle" font-size="10" fill="#475569">Speech Recognition</text>

    <rect x="204" y="22" width="168" height="160" rx="12" fill="#ECFDF5" stroke="#059669" stroke-width="1.5"/>
    <text x="288" y="54" text-anchor="middle" font-size="12" font-weight="bold" fill="#065F46">Groq Chat API</text>
    <text x="288" y="84" text-anchor="middle" font-size="11" fill="#0F172A">openai/gpt-oss-20b</text>
    <text x="288" y="102" text-anchor="middle" font-size="10.5" fill="#475569">+ 120B fallback</text>
    <text x="288" y="138" text-anchor="middle" font-size="10" fill="#475569">Low Reasoning Effort</text>
    <text x="288" y="154" text-anchor="middle" font-size="10" fill="#475569">Instant Answers</text>

    <rect x="388" y="22" width="168" height="160" rx="12" fill="#EFF6FF" stroke="#2563EB" stroke-width="1.5"/>
    <text x="472" y="54" text-anchor="middle" font-size="12" font-weight="bold" fill="#1E3A8A">Edge Neural TTS</text>
    <text x="472" y="84" text-anchor="middle" font-size="11" fill="#0F172A">EmmaNeural / Ava</text>
    <text x="472" y="102" text-anchor="middle" font-size="10.5" fill="#475569">+ gTTS fallback</text>
    <text x="472" y="138" text-anchor="middle" font-size="10" fill="#475569">Crystal-Clear MP3</text>
    <text x="472" y="154" text-anchor="middle" font-size="10" fill="#475569">Voice Streaming</text>

    <rect x="572" y="22" width="168" height="160" rx="12" fill="#F8FAFC" stroke="#64748B" stroke-width="1.5"/>
    <text x="656" y="54" text-anchor="middle" font-size="12" font-weight="bold" fill="#0F172A">Web &amp; SQLite</text>
    <text x="656" y="84" text-anchor="middle" font-size="11" fill="#0F172A">DuckDuckGo Live</text>
    <text x="656" y="102" text-anchor="middle" font-size="10.5" fill="#475569">+ sqlite3 DB</text>
    <text x="656" y="138" text-anchor="middle" font-size="10" fill="#475569">Online Search &amp;</text>
    <text x="656" y="154" text-anchor="middle" font-size="10" fill="#475569">Saved Progress</text>
</svg>
"""

SVG_QUIZ_MINDMAP = """
<svg viewBox="0 0 760 190" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#FFFFFF; font-family:sans-serif;">
    <defs>
        <marker id="qm-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#2563EB"/>
        </marker>
    </defs>

    <rect x="20" y="55" width="155" height="75" rx="12" fill="#EFF6FF" stroke="#2563EB" stroke-width="1.5"/>
    <text x="97" y="88" text-anchor="middle" font-size="12" font-weight="bold" fill="#1E3A8A">Study Source</text>
    <text x="97" y="108" text-anchor="middle" font-size="10.5" fill="#334155">PDF / Topic / Chat</text>

    <line x1="175" y1="92" x2="215" y2="92" stroke="#2563EB" stroke-width="1.8" marker-end="url(#qm-arrow)"/>

    <rect x="217" y="55" width="165" height="75" rx="12" fill="#ECFDF5" stroke="#059669" stroke-width="1.5"/>
    <text x="299" y="88" text-anchor="middle" font-size="12" font-weight="bold" fill="#065F46">ChatGroq JSON</text>
    <text x="299" y="108" text-anchor="middle" font-size="10.5" fill="#334155">Structured Output</text>

    <path d="M 382 80 L 420 42 L 450 42" fill="none" stroke="#2563EB" stroke-width="1.6" marker-end="url(#qm-arrow)"/>
    <line x1="382" y1="92" x2="450" y2="92" stroke="#2563EB" stroke-width="1.6" marker-end="url(#qm-arrow)"/>
    <path d="M 382 104 L 420 144 L 450 144" fill="none" stroke="#2563EB" stroke-width="1.6" marker-end="url(#qm-arrow)"/>

    <rect x="452" y="18" width="285" height="44" rx="10" fill="#EFF6FF" stroke="#2563EB"/>
    <text x="594" y="45" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#1E3A8A">✅ 3-Question Interactive Quiz + Score</text>

    <rect x="452" y="70" width="285" height="44" rx="10" fill="#F8FAFC" stroke="#64748B"/>
    <text x="594" y="97" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#0F172A">🗂️ 4 Revealable Study Flashcards</text>

    <rect x="452" y="122" width="285" height="44" rx="10" fill="#ECFDF5" stroke="#059669"/>
    <text x="594" y="149" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#065F46">🗺️ 4-Branch Concept Mind Map SVG</text>
</svg>
"""

PPT_SLIDES = [
    {
        "title": "Komal AI Studio",
        "subtitle": "Voice-First AI Tutor, Multi-Doc RAG, Online Smart Router & Study Platform",
        "bullets": [
            "Built with Streamlit, LangGraph, Groq API, Edge Neural TTS, and SQLite.",
            "Ask questions by speaking (Whisper STT) or typing, and get written + spoken answers in seconds.",
            "Upload multiple PDF, TXT, or Markdown files for grounded Q&A with page citations.",
            "Includes 1-click Concept Mind Maps, Interactive Quizzes, Flashcards, Live PPT & HTML Export.",
        ],
        "diagram_svg": SVG_OVERVIEW,
        "speaker_notes": "Welcome to Komal AI Studio. It is a fast, voice-first AI learning platform built with Streamlit, LangGraph, Groq, and neural text to speech.",
    },
    {
        "title": "How It Works (End-to-End User Experience)",
        "subtitle": "From Voice or File Upload to Written + Spoken Explanation",
        "bullets": [
            "Step 1 — Input: Upload PDF/TXT/MD study files, record your voice, or type a question.",
            "Step 2 — Transcription: Groq Whisper (whisper-large-v3-turbo) converts WAV speech into text.",
            "Step 3 — Smart Routing: LangGraph routes to PDF RAG, Online Live Web Search, or AI Tutor mode.",
            "Step 4 — Output: Displays a concise written answer, auto-plays clear neural audio, and saves to SQLite.",
        ],
        "diagram_svg": SVG_HOW_IT_WORKS,
        "speaker_notes": "Here is how Komal AI Studio works. First you speak, type, or upload files. Whisper transcribes your voice, LangGraph picks the best route, and the answer is shown and spoken automatically.",
    },
    {
        "title": "Project Structure (Files & Responsibilities)",
        "subtitle": "Clean, Modular Workspace in 04 LangChain/",
        "bullets": [
            "app.py — Main Streamlit web studio (UI, LangGraph agent, RAG, TTS, SQLite, Quiz, Live PPT).",
            "setup.bat & run.bat — One-click Windows environment setup and auto-browser launcher.",
            ".streamlit/config.toml — Enforces the pure white light theme (#FFFFFF).",
            "learnova_study.db & .env — Local SQLite progress database and GROQ_API_KEY configuration.",
        ],
        "diagram_svg": SVG_STRUCTURE,
        "speaker_notes": "The project structure is clean and modular. app.py powers the web studio, setup and run batch files launch it in one click, and SQLite stores study progress locally.",
    },
    {
        "title": "System Architecture & Online Mode",
        "subtitle": "UI Layer → Agentic LangGraph Core → Online Cloud APIs & Local Storage",
        "bullets": [
            "Layer 1 (Komal AI UI): Pure-white dashboard, mic_recorder (WAV), multi-file uploader, SVG diagrams.",
            "Layer 2 (LangGraph Core): AgentState + router_node + TF-IDF local retrieval + SQLite memory.",
            "Layer 3 (Online Mode APIs): Groq Whisper, ChatGroq, Edge Neural TTS, DuckDuckGo Live Search.",
        ],
        "diagram_svg": SVG_ARCHITECTURE_ONLINE,
        "speaker_notes": "The architecture has three layers. Layer one is the UI, layer two is the LangGraph router with local TF-IDF and SQLite, and layer three connects Online Mode APIs for Whisper, Groq Chat, neural speech, and live web search.",
    },
    {
        "title": "APIs & Models Used",
        "subtitle": "High-Speed Inference, Speech & Retrieval Stack",
        "bullets": [
            "Groq Audio API: whisper-large-v3-turbo for fast, accurate English & multi-language speech-to-text.",
            "Groq Chat API (ChatGroq): openai/gpt-oss-20b (low reasoning effort) with openai/gpt-oss-120b fallback.",
            "Neural TTS (edge-tts): en-US-EmmaNeural, AvaNeural, en-IN-NeerjaNeural (+ gTTS fallback).",
            "DuckDuckGo HTML Endpoint & SQLite: Live web search (3s timeout) + local qa_history & quiz_scores.",
        ],
        "diagram_svg": SVG_APIS,
        "speaker_notes": "Komal AI Studio uses Groq Whisper for speech recognition, Groq 20B and 120B models for fast reasoning, Edge neural voices for clear speech, DuckDuckGo for live search, and SQLite for local storage.",
    },
    {
        "title": "Working Flow Mode (Live Interactive Execution)",
        "subtitle": "Watch Every Step Execute Live: Input → Smart Router → Fast Answer + Voice",
        "bullets": [
            "Flow 1 — Input: Speak via Whisper, type a question, or upload study documents.",
            "Flow 2 — Live Route: Automatically highlights the active path (Study Docs, Online Web, or AI Tutor).",
            "Flow 3 — Output & Trace: Streams the answer, plays neural voice, and logs node timings in ms.",
        ],
        "diagram_svg": SVG_WORKFLOW,
        "speaker_notes": "In Working Flow Mode, you can run any question live, watch the active route light up on the graph, and inspect the exact timing of every node.",
    },
    {
        "title": "Behind-the-Scenes Mechanism & Sequence",
        "subtitle": "How Every Request Is Processed in Seconds",
        "bullets": [
            "Audio Deduplication: sha256 hash ensures each voice recording is transcribed only once.",
            "TF-IDF Chunking: Uploaded files are split into 800-char chunks (150 overlap) and scored by IDF weight.",
            "Speech Formatting: _clean_text_for_speech strips markdown/URLs and adds natural sentence pauses.",
        ],
        "diagram_svg": SVG_SEQUENCE,
        "speaker_notes": "Behind the scenes, recordings are deduplicated with SHA-256 hashes, documents are chunked and scored with TF-IDF, and markdown is cleaned for natural neural speech pauses.",
    },
    {
        "title": "Interactive Quiz, Flashcards & Mind Maps",
        "subtitle": "Active Recall & Visual Learning Tools",
        "bullets": [
            "Structured JSON Generation: ChatGroq generates 3 MCQs and 4 flashcards from PDFs or topics.",
            "Instant Grading: Tracks correct answers, shows explanations, and saves scores to SQLite.",
            "Concept Mind Maps: Converts any explanation into a 4-branch pure-white SVG diagram.",
            "Export Anywhere: Download notes as Markdown, slides as PowerPoint (.pptx), or standalone HTML.",
        ],
        "diagram_svg": SVG_QUIZ_MINDMAP,
        "speaker_notes": "Finally, Komal AI Studio turns any topic or PDF into interactive quizzes, flashcards, concept mind maps, and downloadable Markdown, PowerPoint, or standalone HTML decks.",
    },
]


def build_html_presentation(slides: list[dict]) -> str:
    """Build a standalone pure-white interactive HTML slide deck with embedded SVG diagrams."""
    slide_divs = []
    total = len(slides)
    for idx, s in enumerate(slides):
        bullets_html = "".join(f"<li>{html.escape(b)}</li>" for b in s["bullets"])
        diag_html = f'<div class="diag">{s["diagram_svg"]}</div>' if s.get("diagram_svg") else ""
        active_cls = " active" if idx == 0 else ""
        slide_divs.append(
            f"""
            <section class="slide{active_cls}" data-index="{idx}">
                <div class="pill-row">
                    <span class="pill">Slide {idx + 1} of {total}</span>
                    <span class="pill green">Komal AI Studio</span>
                </div>
                <h1>{html.escape(s["title"])}</h1>
                <p class="sub">{html.escape(s["subtitle"])}</p>
                <ul>{bullets_html}</ul>
                {diag_html}
            </section>
            """
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Komal AI Studio — Interactive Presentation</title>
<style>
    * {{ box-sizing: border-box; }}
    body {{
        margin: 0;
        background: #F8FAFC;
        color: #0F172A;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
        display: flex;
        flex-direction: column;
        align-items: center;
        min-height: 100vh;
        padding: 24px;
    }}
    .deck {{
        width: 100%;
        max-width: 1040px;
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 18px;
        padding: 32px 38px;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.05);
    }}
    .slide {{ display: none; }}
    .slide.active {{ display: block; }}
    .pill-row {{ display: flex; gap: 8px; margin-bottom: 12px; }}
    .pill {{
        background: #EFF6FF; border: 1px solid #BFDBFE; color: #1E40AF;
        font-size: 12px; font-weight: 600; padding: 4px 12px; border-radius: 999px;
    }}
    .pill.green {{ background: #ECFDF5; border-color: #A7F3D0; color: #065F46; }}
    h1 {{ margin: 0 0 6px 0; font-size: 28px; color: #0F172A; }}
    .sub {{ margin: 0 0 18px 0; font-size: 16px; font-weight: 600; color: #2563EB; }}
    ul {{ margin: 0 0 18px 0; padding-left: 20px; line-height: 1.65; color: #334155; font-size: 15.5px; }}
    li {{ margin-bottom: 8px; }}
    .diag {{
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 10px;
        background: #FFFFFF;
        margin-top: 12px;
    }}
    .controls {{
        width: 100%;
        max-width: 1040px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-top: 16px;
    }}
    button {{
        background: #2563EB; color: #FFFFFF; border: none; border-radius: 10px;
        padding: 10px 18px; font-size: 14px; font-weight: 600; cursor: pointer;
    }}
    button:disabled {{ background: #CBD5E1; cursor: not-allowed; }}
    .hint {{ color: #64748B; font-size: 13px; }}
</style>
</head>
<body>
    <div class="deck">
        {"".join(slide_divs)}
    </div>
    <div class="controls">
        <button id="prevBtn" onclick="go(-1)">⬅️ Previous</button>
        <span class="hint">Use ⬅️ / ➡️ arrow keys to navigate</span>
        <button id="nextBtn" onclick="go(1)">Next ➡️</button>
    </div>
<script>
    let cur = 0;
    const slides = document.querySelectorAll('.slide');
    function show(idx) {{
        cur = Math.max(0, Math.min(slides.length - 1, idx));
        slides.forEach((s, i) => s.classList.toggle('active', i === cur));
        document.getElementById('prevBtn').disabled = (cur === 0);
        document.getElementById('nextBtn').disabled = (cur === slides.length - 1);
    }}
    function go(delta) {{ show(cur + delta); }}
    document.addEventListener('keydown', (e) => {{
        if (e.key === 'ArrowRight') go(1);
        if (e.key === 'ArrowLeft') go(-1);
    }});
    show(0);
</script>
</body>
</html>"""


def build_pptx_bytes(slides: list[dict]) -> bytes:
    """Create a clean white-themed PowerPoint (.pptx) deck in memory."""
    pptx_mod = _ensure_package("pptx", "python-pptx")
    prs = pptx_mod.Presentation()
    prs.slide_width = pptx_mod.util.Inches(13.333)
    prs.slide_height = pptx_mod.util.Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    for idx, s in enumerate(slides, start=1):
        slide = prs.slides.add_slide(blank_layout)
        # Title
        tb_title = slide.shapes.add_textbox(
            pptx_mod.util.Inches(0.8),
            pptx_mod.util.Inches(0.55),
            pptx_mod.util.Inches(11.7),
            pptx_mod.util.Inches(0.9),
        )
        tf_title = tb_title.text_frame
        tf_title.word_wrap = True
        p_t = tf_title.paragraphs[0]
        p_t.text = s["title"]
        p_t.font.size = pptx_mod.util.Pt(32)
        p_t.font.bold = True
        p_t.font.color.rgb = pptx_mod.dml.color.RGBColor(15, 23, 42)

        # Subtitle
        tb_sub = slide.shapes.add_textbox(
            pptx_mod.util.Inches(0.8),
            pptx_mod.util.Inches(1.35),
            pptx_mod.util.Inches(11.7),
            pptx_mod.util.Inches(0.55),
        )
        tf_sub = tb_sub.text_frame
        tf_sub.word_wrap = True
        p_s = tf_sub.paragraphs[0]
        p_s.text = s["subtitle"]
        p_s.font.size = pptx_mod.util.Pt(18)
        p_s.font.color.rgb = pptx_mod.dml.color.RGBColor(37, 99, 235)

        # Bullets
        tb_body = slide.shapes.add_textbox(
            pptx_mod.util.Inches(0.9),
            pptx_mod.util.Inches(2.15),
            pptx_mod.util.Inches(11.4),
            pptx_mod.util.Inches(4.5),
        )
        tf_body = tb_body.text_frame
        tf_body.word_wrap = True
        for b_idx, bullet in enumerate(s["bullets"]):
            p_b = tf_body.paragraphs[0] if b_idx == 0 else tf_body.add_paragraph()
            p_b.text = f"•  {bullet}"
            p_b.font.size = pptx_mod.util.Pt(19)
            p_b.space_after = pptx_mod.util.Pt(14)
            p_b.font.color.rgb = pptx_mod.dml.color.RGBColor(51, 65, 85)

        # Footer
        tb_foot = slide.shapes.add_textbox(
            pptx_mod.util.Inches(0.8),
            pptx_mod.util.Inches(6.85),
            pptx_mod.util.Inches(11.7),
            pptx_mod.util.Inches(0.4),
        )
        p_f = tb_foot.text_frame.paragraphs[0]
        p_f.text = f"Komal AI Studio  |  Slide {idx} of {len(slides)}"
        p_f.font.size = pptx_mod.util.Pt(12)
        p_f.font.color.rgb = pptx_mod.dml.color.RGBColor(100, 116, 139)

    buf = BytesIO()
    prs.save(buf)
    return buf.getvalue()


with tab_ppt:
    st.subheader("🎞️ Live Interactive Presentation (Komal AI Studio)")
    st.write("Present the full project live in your browser, have the AI speak each slide, or download it as a real `.pptx` PowerPoint file.")

    total_slides = len(PPT_SLIDES)
    if "ppt_index" not in st.session_state:
        st.session_state["ppt_index"] = 0

    nav1, nav2, nav3, nav4 = st.columns([1, 1, 1.3, 1.3])
    with nav1:
        if st.button("⬅️ Previous", use_container_width=True, disabled=(st.session_state["ppt_index"] == 0)):
            st.session_state["ppt_index"] -= 1
            st.session_state.pop("ppt_audio", None)
            st.rerun()
    with nav2:
        if st.button("Next ➡️", use_container_width=True, disabled=(st.session_state["ppt_index"] >= total_slides - 1)):
            st.session_state["ppt_index"] += 1
            st.session_state.pop("ppt_audio", None)
            st.rerun()
    with nav3:
        st.download_button(
            label="🌐 Download HTML",
            data=build_html_presentation(PPT_SLIDES),
            file_name="Komal_AI_Studio_Presentation.html",
            mime="text/html",
            use_container_width=True,
        )
    with nav4:
        if st.button("⬇️ Export .pptx", use_container_width=True):
            try:
                with st.spinner("Building PowerPoint (.pptx)..."):
                    st.session_state["pptx_bytes"] = build_pptx_bytes(PPT_SLIDES)
            except Exception as err:
                st.error(f"Could not build PPTX: {err}")

    if st.session_state.get("pptx_bytes"):
        st.download_button(
            label="📥 Download Komal_AI_Studio_Presentation.pptx",
            data=st.session_state["pptx_bytes"],
            file_name="Komal_AI_Studio_Presentation.pptx",
            mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        )

    # 1-Click Slide Stepper
    step_cols = st.columns(total_slides)
    for s_idx, col in enumerate(step_cols):
        with col:
            is_cur = (s_idx == st.session_state["ppt_index"])
            if st.button(
                f"{s_idx + 1}",
                key=f"ppt_step_{s_idx}",
                type="primary" if is_cur else "secondary",
                use_container_width=True,
                help=PPT_SLIDES[s_idx]["title"],
            ):
                st.session_state["ppt_index"] = s_idx
                st.session_state.pop("ppt_audio", None)
                st.rerun()

    cur_idx = st.session_state["ppt_index"]
    cur_slide = PPT_SLIDES[cur_idx]

    with st.container(border=True):
        st.markdown(
            f'<span class="meta-pill">Slide {cur_idx + 1} of {total_slides}</span>'
            f'<span class="route-pill">Komal AI Studio Deck</span>',
            unsafe_allow_html=True,
        )
        st.markdown(f"## {cur_slide['title']}")
        st.markdown(f"**{cur_slide['subtitle']}**")
        st.divider()
        for bullet in cur_slide["bullets"]:
            st.markdown(f"- {bullet}")

        if cur_slide.get("diagram_svg"):
            components.html(
                f'<div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:12px; padding:10px;">{cur_slide["diagram_svg"]}</div>',
                height=360 if cur_idx == 6 else 245,
            )

        st.divider()
        if st.button("🔊 Present This Slide (Speak)", type="primary"):
            try:
                with st.spinner("Generating slide narration..."):
                    narration_audio, _ = synthesize_speech(
                        text=cur_slide["speaker_notes"],
                        voice_id=selected_voice_id,
                        rate=selected_rate,
                        gtts_lang=lang_cfg["gtts_lang"],
                    )
                st.session_state["ppt_audio"] = narration_audio
            except Exception as err:
                st.error(f"Could not speak slide: {err}")

        if st.session_state.get("ppt_audio"):
            try:
                st.audio(
                    st.session_state["ppt_audio"],
                    format="audio/mp3",
                    autoplay=True,
                )
            except TypeError:
                st.audio(
                    st.session_state["ppt_audio"],
                    format="audio/mp3",
                )
