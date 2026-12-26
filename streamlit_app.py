"""SmartTutor Streamlit app. Offline fixtures are the default."""
import os
import streamlit as st

from utils.tutor_bot import (OfflineProvider, LiveProvider, TutorError,
                             tutor_bot, generate_quiz_question)

st.set_page_config(page_title="SmartTutor | ICT Learning Assistant", page_icon="📚", layout="wide")

st.title("📚 SmartTutor")
st.caption("ICT learning assistant · Search resources and practice with interactive quizzes")
live_enabled = os.getenv("SMARTTUTOR_ENABLE_LIVE") == "1"
modes = ["Offline demo", "Live providers"] if live_enabled else ["Offline demo"]
mode = st.sidebar.radio("Mode", modes)
st.sidebar.markdown("**Workflow**")
st.sidebar.write("Question → query → resource search")
st.sidebar.write("Topic → quiz → answer → feedback")
if mode == "Offline demo":
    st.info("Offline demo: curated fixtures, no AI or search API calls, no keys required. Topics: Python, SQL, Networking, Git.")
    provider = OfflineProvider()
else:
    st.warning("Live mode can send your questions to external AI and search services and incur charges. Do not enter student names, personal or sensitive data.")
    try:
        provider = LiveProvider.from_env()
    except TutorError as exc:
        st.error(str(exc))
        st.stop()

if st.session_state.get("last_mode") != mode:
    for key in ("search_result", "search_error", "quiz", "quiz_error", "quiz_feedback", "answer_option"):
        st.session_state.pop(key, None)
    st.session_state.last_mode = mode

def clear_feedback():
    st.session_state.quiz_feedback = None


search_col, quiz_col = st.columns(2, gap="large")
with search_col:
    st.header("Learn with resources")
    question = st.text_input("What ICT topic would you like help with?", key="question_input", placeholder="e.g. How do SQL joins work?", max_chars=300)
    if st.button("Search resources", key="search_button", type="primary"):
        st.session_state.search_result = None
        st.session_state.search_error = None
        try:
            with st.spinner("Searching resources..."):
                st.session_state.search_result = tutor_bot(question, provider)
        except TutorError as exc:
            st.session_state.search_error = str(exc)
    if st.session_state.get("search_error"):
        st.warning(st.session_state.search_error)
    result = st.session_state.get("search_result")
    if result:
        st.caption(result.mode)
        st.write("Search query")
        st.code(result.query, language=None)
        if not result.resources:
            st.warning("No resources found. Try Python, SQL, Networking or Git in offline mode.")
        for resource in result.resources:
            st.text(resource.title)
            st.link_button("Open resource ↗", resource.url, help=resource.url)
        st.caption("Review external resources before using them in class. A search result is not a verified answer.")

with quiz_col:
    st.header("Test your understanding")
    topic = st.text_input("Quiz topic", key="quiz_topic", placeholder="e.g. Python", max_chars=300)
    if st.button("Generate quiz", key="quiz_button", type="primary"):
        st.session_state.quiz = None
        st.session_state.quiz_error = None
        st.session_state.quiz_feedback = None
        st.session_state.pop("answer_option", None)
        try:
            with st.spinner("Preparing quiz..."):
                st.session_state.quiz = generate_quiz_question(topic, provider)
        except TutorError as exc:
            st.session_state.quiz_error = str(exc)
    if st.session_state.get("quiz_error"):
        st.warning(st.session_state.quiz_error)
    quiz = st.session_state.get("quiz")
    if quiz:
        st.text(quiz.question)
        choice = st.radio("Choose an answer", quiz.options, index=None, key="answer_option", on_change=clear_feedback)
        if st.button("Check answer", key="check_answer"):
            if choice is None:
                st.session_state.quiz_feedback = ("warning", "Choose one option first.")
            else:
                correct = quiz.check(quiz.options.index(choice))
                st.session_state.quiz_feedback = (
                    "success" if correct else "error",
                    "Correct!" if correct else f"Not quite. Correct answer: {quiz.options[quiz.correct_index]}",
                )
        feedback = st.session_state.get("quiz_feedback")
        if feedback:
            level, message = feedback
            getattr(st, level)(message)
            if level != "warning":
                st.text(quiz.explanation)

st.divider()
st.caption("Educational prototype. Live-generated quizzes should be reviewed by a teacher for correctness; no learner profiles or stored student records.")
