import streamlit as st
import requests

st.set_page_config(
    page_title="English to Urdu Translator",
    page_icon="🌐",
    layout="centered",
)

st.title("🌐 English to Urdu Translator")
st.write("Enter English text and translate it into Urdu using your own Groq API key.")

with st.sidebar:
    st.header("API Settings")
    api_key = st.text_input(
        "Your Groq API Key",
        type="password",
        placeholder="gsk_...",
    )
    model = st.selectbox(
        "Choose a model",
        [
            "llama-3.1-8b-instant",
            "llama-3.3-70b-versatile",
        ],
    )

english_text = st.text_area(
    "English text",
    height=180,
    placeholder="Type an English word or sentence...",
)

if st.button("Translate to Urdu", type="primary", use_container_width=True):
    if not api_key.strip():
        st.warning("Please enter your own Groq API key in the sidebar.")
    elif not english_text.strip():
        st.warning("Please enter some English text.")
    else:
        headers = {
            "Authorization": f"Bearer {api_key.strip()}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are an English-to-Urdu translator. Translate the user's "
                        "English text into clear, natural Urdu script. Preserve its "
                        "meaning and tone. Return only the Urdu translation."
                    ),
                },
                {"role": "user", "content": english_text.strip()},
            ],
            "temperature": 0.2,
        }

        try:
            with st.spinner("Translating..."):
                response = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=60,
                )

            if response.status_code == 200:
                result = response.json()
                translation = result["choices"][0]["message"]["content"].strip()
                st.subheader("Urdu Translation")
                st.text_area("Result", value=translation, height=180)
                st.download_button(
                    "Download translation",
                    data=translation.encode("utf-8"),
                    file_name="urdu_translation.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
            else:
                try:
                    details = response.json().get("error", {}).get("message", response.text)
                except ValueError:
                    details = response.text
                st.error(f"Groq API error ({response.status_code}): {details}")

        except requests.exceptions.Timeout:
            st.error("The request timed out. Please try again.")
        except requests.exceptions.RequestException as exc:
            st.error(f"Network error: {exc}")
        except (KeyError, IndexError, TypeError, ValueError):
            st.error("The API returned an unexpected response. Please try again.")

st.caption("Your API key is entered by you and is not saved in the app.")
