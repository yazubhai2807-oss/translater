import streamlit as st
import requests

# -------------------- Page setup --------------------
st.set_page_config(
    page_title="LingoDesk | AI Translator",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -------------------- Styling --------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');

    .stApp {
        background:
            radial-gradient(circle at 8% 8%, rgba(225, 190, 130, .17), transparent 25%),
            radial-gradient(circle at 92% 18%, rgba(117, 145, 126, .14), transparent 25%),
            #f6f3ed;
        color: #24332d;
        font-family: 'DM Sans', sans-serif;
    }
    .block-container {max-width: 1120px; padding-top: 2rem; padding-bottom: 3rem;}
    .hero {
        background: linear-gradient(120deg, #203b32 0%, #315746 58%, #52715d 100%);
        color: #fffaf0;
        border-radius: 25px;
        padding: 34px 38px;
        position: relative;
        overflow: hidden;
        box-shadow: 0 18px 45px rgba(35, 58, 46, .16);
        margin-bottom: 25px;
    }
    .hero:after {
        content: "✎";
        position: absolute;
        right: 40px;
        top: -30px;
        font-size: 180px;
        color: rgba(255,255,255,.08);
        transform: rotate(-15deg);
        font-family: serif;
    }
    .eyebrow {
        color: #e8c98f;
        font-size: 12px;
        letter-spacing: 3px;
        font-weight: 800;
        text-transform: uppercase;
        margin-bottom: 10px;
    }
    .hero h1 {
        color: #fffaf0;
        font-family: 'Playfair Display', Georgia, serif;
        font-size: clamp(34px, 5vw, 52px);
        line-height: 1.08;
        margin: 0 0 10px 0;
    }
    .hero p {color: #e5e9df; font-size: 16px; margin: 0; max-width: 650px;}
    .section-label {
        color: #607367;
        text-transform: uppercase;
        font-size: 11px;
        letter-spacing: 2px;
        font-weight: 800;
        margin: 4px 0 10px;
    }
    .panel-title {
        font-family: 'Playfair Display', Georgia, serif;
        color: #263d32;
        font-size: 25px;
        font-weight: 700;
        margin: 0 0 5px;
    }
    .panel-subtitle {color: #78857c; font-size: 13px; margin-bottom: 15px;}
    div[data-testid="stTextArea"] textarea {
        background: #fffefa;
        border: 1px solid #e6e0d4;
        border-radius: 15px;
        color: #263d32;
        font-size: 16px;
        line-height: 1.6;
        padding: 16px;
    }
    div[data-testid="stTextArea"] textarea:focus {
        border-color: #6b8b72;
        box-shadow: 0 0 0 1px #6b8b72;
    }
    div[data-testid="stSelectbox"] > div > div {
        background: #fffefa;
        border-radius: 12px;
        border-color: #e6e0d4;
    }
    .stButton > button {
        background: #c58e4d;
        color: #fff;
        border: 0;
        border-radius: 12px;
        min-height: 48px;
        font-weight: 700;
        letter-spacing: .2px;
        box-shadow: 0 7px 16px rgba(157, 107, 51, .18);
    }
    .stButton > button:hover {background: #ae783d; color: #fff; border: 0;}
    .result-card {
        background: #fffefa;
        border: 1px solid #e9e2d6;
        border-left: 5px solid #c58e4d;
        border-radius: 15px;
        padding: 20px 22px;
        color: #263d32;
        font-size: 18px;
        line-height: 1.8;
        min-height: 115px;
        white-space: pre-wrap;
        overflow-wrap: anywhere;
    }
    .tip {
        background: rgba(255,255,255,.65);
        border: 1px solid #e9e2d6;
        border-radius: 14px;
        padding: 13px 16px;
        color: #6f7c72;
        font-size: 13px;
    }
    .footer {
        color: #8a938b;
        text-align: center;
        font-size: 12px;
        margin-top: 32px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -------------------- Header --------------------
st.markdown(
    """
    <div class="hero">
        <div class="eyebrow">✦ Your language workspace</div>
        <h1>LingoDesk</h1>
        <p>A calm, simple space to turn your words into another language.
        Write naturally, choose a language, and let AI help with the translation.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# -------------------- Language options --------------------
languages = [
    "Urdu",
    "Arabic",
    "Hindi",
    "Bengali",
    "Chinese (Simplified)",
    "Chinese (Traditional)",
    "Japanese",
    "Korean",
    "French",
    "Spanish",
    "German",
    "Italian",
    "Portuguese",
    "Russian",
    "Turkish",
    "Persian (Farsi)",
    "Pashto",
    "Sindhi",
    "Punjabi",
    "Dutch",
    "Indonesian",
    "Malay",
    "Thai",
    "Vietnamese",
    "Greek",
    "Hebrew",
    "Swahili",
    "English",
]

left, right = st.columns([1.05, 1], gap="large")

with left:
    st.markdown('<div class="section-label">01 — Your text</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">What would you like to say?</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-subtitle">Enter an English word, sentence, or longer passage.</div>', unsafe_allow_html=True)
    english_text = st.text_area(
        "Source text",
        height=245,
        placeholder="The world is full of beautiful languages...",
        label_visibility="collapsed",
    )
    st.caption(f"Characters: {len(english_text)}")

with right:
    st.markdown('<div class="section-label">02 — Translation settings</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Choose your language</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-subtitle">Select the language you want your text translated into.</div>', unsafe_allow_html=True)

    target_language = st.selectbox(
        "Translate into",
        options=languages,
        index=0,
        help="Choose from the available target languages.",
    )

    with st.expander("Advanced settings"):
        api_key = st.text_input(
            "Your Groq API key",
            type="password",
            placeholder="Paste your personal Groq API key",
            help="Each visitor enters their own API key. Do not share it.",
        )
        model = st.text_input(
            "Groq model ID",
            value="openai/gpt-oss-120b",
            help="If this model is unavailable to your account, enter another active model ID from Groq Console.",
        )

    st.markdown(
        '<div class="tip">📚 <b>Translation tip:</b> For the best result, include the full sentence and its context.</div>',
        unsafe_allow_html=True,
    )
    translate_clicked = st.button("✦  Translate my text", type="primary", use_container_width=True)

# -------------------- Translation action --------------------
if translate_clicked:
    if not english_text.strip():
        st.warning("Please enter the English text you want to translate.")
    elif not api_key.strip():
        st.warning("Open Advanced settings and enter your own Groq API key.")
    elif not model.strip():
        st.warning("Please enter a Groq model ID.")
    else:
        headers = {
            "Authorization": f"Bearer {api_key.strip()}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model.strip(),
            "messages": [
                {
                    "role": "system",
                    "content": (
                        f"You are a professional translator. Translate the user's text "
                        f"from English into {target_language}. Preserve the meaning, tone, "
                        f"and formatting. Use natural, fluent {target_language}. "
                        "Return only the translation, without explanations or a preface."
                    ),
                },
                {"role": "user", "content": english_text.strip()},
            ],
            "temperature": 0.2,
        }

        try:
            with st.spinner(f"Translating into {target_language}..."):
                response = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=90,
                )

            if response.ok:
                data = response.json()
                translation = data["choices"][0]["message"]["content"].strip()
                st.markdown("---")
                st.markdown('<div class="section-label">03 — Your translation</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="panel-title">Your text in {target_language}</div>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="result-card">{translation}</div>',
                    unsafe_allow_html=True,
                )
                st.download_button(
                    "⬇ Download translation (.txt)",
                    data=translation.encode("utf-8"),
                    file_name=f"translation_{target_language.lower().replace(' ', '_')}.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
            else:
                try:
                    error_data = response.json()
                    error_info = error_data.get("error", {})
                    message = error_info.get("message", response.text)
                    code = error_info.get("code", "")
                except ValueError:
                    message, code = response.text, ""

                if response.status_code == 401:
                    st.error("Your Groq API key was rejected. Please check the key and try again.")
                elif response.status_code == 404 or code == "model_not_found":
                    st.error("The selected model is unavailable. Check its model ID in Groq Console.")
                elif response.status_code == 429:
                    st.error("Groq rate limit reached. Please wait and try again.")
                else:
                    st.error(f"Groq API error ({response.status_code}): {message}")

        except requests.exceptions.Timeout:
            st.error("The request took too long. Please try again.")
        except requests.exceptions.RequestException as exc:
            st.error(f"Network error: {exc}")
        except (KeyError, IndexError, TypeError, ValueError):
            st.error("The API returned an unexpected response. Please try again.")

st.markdown(
    '<div class="footer">LINGODESK · Made for words that travel ✦<br>Your API key is entered by you and is not saved by this app.</div>',
    unsafe_allow_html=True,
)
