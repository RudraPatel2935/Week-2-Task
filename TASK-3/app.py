"""Streamlit interface for AI-powered writing with Gemini Flash-Lite."""

from __future__ import annotations

import html
import json
import os

import streamlit as st
import streamlit.components.v1 as components
from streamlit.errors import StreamlitSecretNotFoundError

from content_generator import (
    ContentGenerationError,
    build_prompt,
    count_words,
    generate_content,
)


TONES = (
    "Professional",
    "Conversational",
    "Friendly",
    "Persuasive",
    "Informative",
    "Playful",
)
CONTENT_TYPES = ("Blog post", "Social media caption")

st.set_page_config(
    page_title="Draftly | AI Writing Studio",
    page_icon="✍️",
    layout="centered",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root {
        --ink: #edf2ff;
        --muted: #9da9c0;
        --panel: #151c2d;
        --line: #28334a;
        --accent: #9b8cff;
    }
    .stApp {
        background:
            radial-gradient(ellipse at 18% 0%, rgba(120, 97, 255, .16), transparent 34rem),
            #0d1220;
        color: var(--ink);
        font-family: 'DM Sans', sans-serif;
    }
    h1, h2, h3 { font-family: 'Manrope', sans-serif !important; }
    .hero { padding: 2rem 0 1.2rem; }
    .eyebrow {
        color: #b7aaff; text-transform: uppercase; letter-spacing: .16em;
        font-size: .73rem; font-weight: 700;
    }
    .hero h1 {
        font-size: clamp(2.4rem, 7vw, 3.7rem); letter-spacing: -.055em;
        margin: .35rem 0 .45rem; color: #f7f8ff;
    }
    .hero p { color: var(--muted); font-size: 1.05rem; max-width: 39rem; }
    .section-label {
        color: #d7dded; font-size: .85rem; font-weight: 700;
        letter-spacing: .04em; margin: .35rem 0 .6rem;
    }
    div[data-testid="stTextInput"] input,
    div[data-testid="stTextArea"] textarea,
    div[data-testid="stSelectbox"] [data-baseweb="select"] > div {
        background: #121a2a; border-color: var(--line); border-radius: 12px;
    }
    .stButton > button {
        border-radius: 11px; min-height: 2.8rem; font-weight: 700;
        border: 1px solid var(--line); transition: transform .15s ease;
    }
    .stButton > button:hover { transform: translateY(-1px); border-color: var(--accent); }
    .stButton > button[kind="primary"] {
        background: linear-gradient(110deg, #7666ef, #9b75ec);
        border: 0; color: white;
    }
    .result-card {
        background: linear-gradient(145deg, rgba(24,32,50,.96), rgba(17,24,39,.96));
        border: 1px solid var(--line); border-radius: 16px;
        padding: 1rem 1.25rem; margin: .6rem 0 1rem;
    }
    .result-kicker {
        color: #b7aaff; font-size: .74rem; font-weight: 700;
        letter-spacing: .1em; text-transform: uppercase;
    }
    div[data-testid="stMetric"] {
        background: #151c2d; border: 1px solid var(--line);
        border-radius: 12px; padding: .8rem 1rem;
    }
    .stAlert { border-radius: 12px; }
    footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)


def get_api_key() -> str | None:
    """Read the API key from the environment, then Streamlit secrets."""
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        return api_key
    try:
        return st.secrets.get("GEMINI_API_KEY")
    except StreamlitSecretNotFoundError:
        return None


def copy_button(content: str) -> None:
    """Render a copy control with a fallback for browsers without Clipboard API."""
    safe_content = json.dumps(content)
    button_html = f"""
    <button id="copy" type="button" aria-label="Copy generated content"
      style="width:100%;height:42px;border:1px solid #39445b;border-radius:10px;
      background:#151c2d;color:#edf2ff;font:600 14px 'DM Sans',sans-serif;
      cursor:pointer">Copy content</button>
    <script>
      const text = {safe_content};
      const button = document.getElementById("copy");
      button.addEventListener("click", async () => {{
        try {{
          if (navigator.clipboard && window.isSecureContext) {{
            await navigator.clipboard.writeText(text);
          }} else {{
            const field = document.createElement("textarea");
            field.value = text;
            field.style.position = "fixed";
            field.style.opacity = "0";
            document.body.appendChild(field);
            field.select();
            if (!document.execCommand("copy")) throw new Error("Copy failed");
            field.remove();
          }}
          button.textContent = "Copied!";
          setTimeout(() => button.textContent = "Copy content", 1600);
        }} catch (error) {{
          button.textContent = "Copy unavailable";
          setTimeout(() => button.textContent = "Copy content", 2200);
        }}
      }});
    </script>
    """
    components.html(button_html, height=48)


def run_generation(action: str, topic: str, tone: str, content_type: str) -> None:
    """Generate or refine content, surfacing expected errors in the UI."""
    if action == "refine":
        prompt = build_prompt(
            topic=topic,
            tone=tone,
            content_type=content_type,
            refinement=st.session_state.get("refinement", ""),
            previous_content=st.session_state.get("generated_content", ""),
        )
    else:
        prompt = build_prompt(topic=topic, tone=tone, content_type=content_type)

    api_key = get_api_key()
    if not api_key:
        st.error(
            "Gemini API key not found. Set `GEMINI_API_KEY` or add it to "
            "`.streamlit/secrets.toml`."
        )
        return

    try:
        with st.spinner("Writing your draft…"):
            st.session_state["generated_content"] = generate_content(prompt, api_key)
            st.session_state["generated_type"] = content_type
        st.session_state.pop("generation_error", None)
    except (ValueError, ContentGenerationError) as error:
        st.session_state["generation_error"] = str(error)


st.markdown(
    """
    <div class="hero">
      <div class="eyebrow">AI writing studio · Gemini Flash-Lite</div>
      <h1>Make a first draft<br>feel like your best one.</h1>
      <p>Turn a clear idea into thoughtful content, shaped to your voice and ready to refine.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="section-label">01 &nbsp; Tell us what to write</div>', unsafe_allow_html=True)
topic = st.text_input(
    "Topic",
    placeholder="e.g. How small teams can make remote work feel connected",
    key="topic",
    label_visibility="collapsed",
)
left, right = st.columns(2)
with left:
    tone = st.selectbox("Tone", TONES, key="tone")
with right:
    content_type = st.selectbox("Content type", CONTENT_TYPES, key="content_type")

generate_col, regenerate_col = st.columns(2)
with generate_col:
    generate_clicked = st.button("✦  Generate draft", type="primary", use_container_width=True)
with regenerate_col:
    regenerate_clicked = st.button(
        "↻  Regenerate", use_container_width=True, disabled=not bool(
            st.session_state.get("generated_content")
        )
    )

if generate_clicked or regenerate_clicked:
    try:
        run_generation("generate", topic, tone, content_type)
    except ValueError as error:
        st.session_state["generation_error"] = str(error)

if st.session_state.get("generation_error"):
    st.error(st.session_state.pop("generation_error"))

generated_content = st.session_state.get("generated_content")
if generated_content:
    st.markdown("---")
    st.markdown(
        f'<div class="section-label">02 &nbsp; Your {html.escape(st.session_state.get("generated_type", content_type).lower())}</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="result-card"><div class="result-kicker">Your draft</div></div>', unsafe_allow_html=True)
    st.markdown(generated_content)

    metric_words, metric_chars, copy_col = st.columns([1, 1, 1])
    with metric_words:
        st.metric("Words", count_words(generated_content))
    with metric_chars:
        st.metric("Characters", len(generated_content))
    with copy_col:
        st.markdown("<div style='height:7px'></div>", unsafe_allow_html=True)
        copy_button(generated_content)

    st.markdown('<div class="section-label">03 &nbsp; Refine your draft</div>', unsafe_allow_html=True)
    st.text_area(
        "Refinement instructions",
        placeholder="e.g. Make the opening warmer and shorten the conclusion",
        key="refinement",
        height=85,
        label_visibility="collapsed",
    )
    if st.button("✎  Refine draft", use_container_width=True):
        try:
            run_generation("refine", topic, tone, st.session_state.get("generated_type", content_type))
            st.rerun()
        except ValueError as error:
            st.error(str(error))

st.markdown(
    "<p style='color:#7f8ba3;font-size:.78rem;text-align:center;margin-top:2rem'>"
    "Review AI-generated facts before publishing. Your API key stays in your environment or Streamlit secrets."
    "</p>",
    unsafe_allow_html=True,
)
