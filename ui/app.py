import os

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("WORKOUT_API_URL", "http://127.0.0.1:8000/workout-plan")

GOALS = ["Build muscle", "Lose fat", "General fitness", "Improve endurance"]
EXPERIENCE = ["Beginner", "Intermediate", "Advanced"]
EQUIPMENT = ["No equipment", "Home dumbbells", "Full gym"]
DAYS_PER_WEEK = list(range(1, 8))

st.set_page_config(page_title="Workout Plan Generator", page_icon="🏋️")
st.title("Workout Plan Generator")
st.write("Tell us about your goals and we'll build a weekly plan for you.")

with st.form("workout_form"):
    goal = st.selectbox("Fitness goal", GOALS)
    experience = st.selectbox("Experience level", EXPERIENCE)
    days_per_week = st.selectbox("Training days per week", DAYS_PER_WEEK, index=2)
    equipment = st.multiselect(
        "Equipment available", EQUIPMENT, default=["No equipment"]
    )
    limitations = st.text_input(
        "Injuries or limitations (optional)",
        placeholder="e.g. bad knees",
        max_chars=300,
    )
    submitted = st.form_submit_button("Generate plan", type="primary")

if submitted:
    if not equipment:
        st.warning("Please select at least one equipment option.")
        st.stop()

    sanitized_limitations = limitations.strip() if limitations else ""

    params = {
        "goal": goal,
        "experience": experience,
        "days_per_week": days_per_week,
        "equipment": equipment,  # requests repeats the key for list values
    }
    if sanitized_limitations:
        params["limitations"] = sanitized_limitations

    with st.spinner("Building your plan..."):
        try:
            response = requests.get(API_URL, params=params, timeout=120)
        except requests.RequestException as exc:
            st.error(f"Could not reach the workout API at {API_URL}: {exc}")
            st.stop()

    if response.status_code != 200:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        
        if "Groq" in detail or "groq" in detail or "rate_limit" in detail or "rate limit" in detail or response.status_code == 429:
            friendly_msg = "⚠️ The AI service is currently experiencing high demand or rate limits. Please wait a moment and try again."
        elif response.status_code >= 500:
            friendly_msg = "⚠️ We encountered a temporary server error while generating your workout plan. Please try again later."
        else:
            friendly_msg = f"⚠️ Unable to generate your workout plan: {detail}"
        
        st.error(friendly_msg)
    else:
        data = response.json()
        plan = data.get("plan")
        
        if not plan or not plan.strip() or plan.strip().lower() == "none":
            st.error("⚠️ The AI returned an empty response. Please try generating your plan again.")
        else:
            st.subheader("Your weekly plan")
            st.markdown(plan)
            if data.get("finish_reason") == "length":
                st.warning("⚠️ The workout plan was cut off because it reached the maximum token output limit. Please consider requesting fewer days or a simpler plan.")
            elif data.get("finish_reason") and data.get("finish_reason") != "stop":
                st.warning(f"⚠️ Note: The plan generation finished due to: {data.get('finish_reason')}")
            if "limitations" in params:
                st.caption(
                    "Disclaimer: This plan is not medical advice. Please consult a doctor "
                    "or physical therapist before starting, especially with injuries."
                )
