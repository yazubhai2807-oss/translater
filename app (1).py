import streamlit as st
from groq import Groq

st.set_page_config(
    page_title="English to Urdu Translator",
    page_icon="🌐",
    layout="centered",
)

st.title("🌐 English to Urdu Translator")
st.caption("Translate English words and sentences into natural Urdu using your own Groq API key.")

with st.sidebar:
    st.header("⚙️ Settings")
    api_key = st.text_input(
        "Your Groq API Key",
        type="password",
        placeholder="Paste your Groq API key here",
        help="Your key is entered by you in this app. Do not share it with anyone.",
    )
    model = st.selectbox(
        "Groq model",
        options=[
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
            "openai/gpt-oss-20b",
        ],
        index=1,
        help="If a model is unavailable on your Groq account, select another available model.",
    )

st.subheader("Enter English text")
english_text = st.text_area(
    "English",
    height=180,
    placeholder="Type or paste an English word or sentence here...",
    label_visibility="collapsed",
)

translate = st.button("Translate to Urdu", type="primary", use_container_width=True)

if translate:
    if not api_key.strip():
        st.warning("Please enter your Groq API key in the sidebar.")
    elif not english_text.strip():
        st.warning("Please enter an English word or sentence first.")
    else:
        try:
            client = Groq(api_key=api_key.strip())
            with st.spinner("Translating..."):
                completion = client.chat.completions.create(
                    model=model,
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "You are an English-to-Urdu translator. "
                                "Translate the user's English word or text into clear, "
                                "natural Urdu script. Preserve the original meaning and tone. "
                                "Return only the Urdu translation, without explanations, "
                                "labels, or quotation marks. If the input is already Urdu, "
                                "briefly say in Urdu that it is already in Urdu."
                            ),
                        },
                        {"role": "user", "content": english_text.strip()},
                    ],
                    temperature=0.2,
                )

            urdu_translation = completion.choices[0].message.content.strip()
            st.subheader("Urdu Translation")
            st.text_area(
                "Translation",
                value=urdu_translation,
                height=180,
                label_visibility="collapsed",
            )
            st.download_button(
                "Download translation (.txt)",
                data=urdu_translation.encode("utf-8"),
                file_name="urdu_translation.txt",
                mime="text/plain",
                use_container_width=True,
            )
        except Exception as exc:
            st.error(
                "Translation failed. Check your API key, selected model, and internet connection."
            )
            st.caption(f"Technical details: {exc}")

st.divider()
st.caption("Your API key is not stored by this app. Enter it again when you start a new session.")
