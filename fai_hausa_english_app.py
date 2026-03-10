import warnings
warnings.filterwarnings("ignore")

import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
import os
import json

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("OPENAI_API_KEY")

# Initialize OpenAI client
client = OpenAI(api_key=api_key)

# --------- USAGE TRACKING FUNCTIONS ---------

def load_usage():
    if not os.path.exists("usage.json"):
        with open("usage.json", "w") as f:
            json.dump({"total_translations": 0}, f)

    with open("usage.json", "r") as f:
        return json.load(f)

def save_usage(data):
    with open("usage.json", "w") as f:
        json.dump(data, f)

# --------------------------------------------

st.set_page_config(page_title="AI Hausa-English Translator", page_icon="🌍")

st.title("🌍 AI Hausa ↔ English Translator")

st.write("Translate Hausa ↔ English using AI")

# Show total translations in sidebar
usage = load_usage()
st.sidebar.write("Total translations:", usage["total_translations"])

# Translation session limit
if "translation_count" not in st.session_state:
    st.session_state.translation_count = 0

MAX_TRANSLATIONS = 20

text = st.text_area("Enter text to translate")

if st.button("Translate"):

    if st.session_state.translation_count >= MAX_TRANSLATIONS:
        st.error("Daily free limit reached (20 translations).")

    elif text.strip() == "":
        st.warning("Please enter text.")

    else:

        prompt = f"""
You are a professional Hausa-English translator.

Use standard Hausa commonly used in Northern Nigeria.

Examples:

Hausa: Ina kwana
English: Good morning

Hausa: Yaya aiki
English: How is work

English: Thank you
Hausa: Na gode

English: I am going to the market
Hausa: Zan je kasuwa

Now translate the following text.

Text:
{text}
"""

        with st.spinner("Translating... Please wait"):

            response = client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert Hausa-English translator. Use clear and standard Hausa used in Northern Nigeria and avoid literal translations."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0
            )

        translation = response.choices[0].message.content

        st.success("Translation completed")

        st.subheader("Translation")
        st.text_area("Result", translation, height=150)

        # Update session translation count
        st.session_state.translation_count += 1
        st.info(f"Used today: {st.session_state.translation_count}/20")

        # Update total translations
        usage = load_usage()
        usage["total_translations"] += 1
        save_usage(usage)

        # Download translation
        st.download_button(
            "Download Translation",
            translation,
            file_name="translation.txt"
        )