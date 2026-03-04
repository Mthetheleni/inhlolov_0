import streamlit as st
import pandas as pd
import uuid
import json
import os
from datetime import datetime

st.set_page_config(page_title="IsiZulu Survey Platform", layout="centered")

# -------------------------
# STORAGE INITIALIZATION
# -------------------------

if "survey" not in st.session_state:
    st.session_state.survey = None

if "responses" not in st.session_state:
    st.session_state.responses = []

# -------------------------
# MAIN MENU
# -------------------------

st.title("📝 IsiZulu Online Survey Platform")

mode = st.radio(
    "Khetha imodi:",
    ["Yakha Ucwaningo (Create Survey)", 
     "Phendula Ucwaningo (Take Survey)", 
     "Landa Izimpendulo (Download Responses)"]
)

# =====================================================
# 1️⃣ CREATE SURVEY MODE
# =====================================================

if mode == "Yakha Ucwaningo (Create Survey)":

    st.header("Yakha Ucwaningo Olusha")

    survey_title = st.text_input("Isihloko Socwaningo:")
    survey_description = st.text_area("Incazelo Yocwaningo:")

    if "questions" not in st.session_state:
        st.session_state.questions = []

    st.subheader("Engeza Umbuzo")

    q_text = st.text_input("Umbuzo:")
    q_type = st.selectbox("Uhlobo Lombuzo:", ["Likert Scale", "Multiple Choice", "Text Response"])

    new_question = {}

    if q_type == "Likert Scale":
        min_scale = st.number_input("Inani elincane:", value=1)
        max_scale = st.number_input("Inani elikhulu:", value=5)
        new_question = {
            "id": str(uuid.uuid4()),
            "text": q_text,
            "type": "likert",
            "min": min_scale,
            "max": max_scale
        }

    elif q_type == "Multiple Choice":
        options = st.text_area("Faka izinketho (separate by commas):")
        option_list = [opt.strip() for opt in options.split(",") if opt.strip()]
        new_question = {
            "id": str(uuid.uuid4()),
            "text": q_text,
            "type": "multiple_choice",
            "options": option_list
        }

    elif q_type == "Text Response":
        new_question = {
            "id": str(uuid.uuid4()),
            "text": q_text,
            "type": "text"
        }

    if st.button("Engeza Umbuzo"):
        if q_text:
            st.session_state.questions.append(new_question)
            st.success("Umbuzo wengeziwe!")
        else:
            st.error("Umbuzo awunakuba yize.")

    st.divider()
    st.subheader("Imibuzo Ekho")

    for i, q in enumerate(st.session_state.questions):
        st.write(f"{i+1}. {q['text']} ({q['type']})")

    if st.button("Gcina Ucwaningo"):
        if survey_title and st.session_state.questions:
            st.session_state.survey = {
                "title": survey_title,
                "description": survey_description,
                "questions": st.session_state.questions
            }
            st.success("Ucwaningo lugciniwe! Manje lungaphendulwa.")
        else:
            st.error("Gcwalisa isihloko futhi ungeze okungenani umbuzo oyedwa.")

# =====================================================
# 2️⃣ TAKE SURVEY MODE
# =====================================================

elif mode == "Phendula Ucwaningo (Take Survey)":

    if not st.session_state.survey:
        st.warning("Akukho cwaningo olukhona okwamanje.")
        st.stop()

    survey = st.session_state.survey

    st.header(survey["title"])
    st.write(survey["description"])

    participant_id = str(uuid.uuid4())
    responses = {
        "participant_id": participant_id,
        "timestamp": datetime.now().isoformat()
    }

    st.divider()

    for question in survey["questions"]:
        st.subheader(question["text"])

        if question["type"] == "likert":
            response = st.slider(
                "Khetha:",
                int(question["min"]),
                int(question["max"])
            )
            responses[question["id"]] = response

        elif question["type"] == "multiple_choice":
            response = st.radio("Khetha:", question["options"])
            responses[question["id"]] = response

        elif question["type"] == "text":
            response = st.text_area("Impendulo yakho:")
            responses[question["id"]] = response

        st.divider()

    if st.button("Thumela"):
        st.session_state.responses.append(responses)
        st.success("Izimpendulo zithunyelwe. Siyabonga!")

# =====================================================
# 3️⃣ DOWNLOAD RESPONSES MODE
# =====================================================

elif mode == "Landa Izimpendulo (Download Responses)":

    if not st.session_state.responses:
        st.warning("Azikho izimpendulo okwamanje.")
        st.stop()

    st.header("Izimpendulo Zocwaningo")

    df = pd.DataFrame(st.session_state.responses)

    st.dataframe(df)

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Landa njenge CSV",
        data=csv,
        file_name="survey_responses.csv",
        mime="text/csv"
    )

    st.success("Ungalanda izimpendulo bese uzihlaziya ku-R, Python, SPSS, njll.")
