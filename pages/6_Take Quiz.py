"""
Take Quiz Page - Interactive quiz mode with pre-loaded and generated questions
"""

import streamlit as st
import os
from datetime import datetime

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcq_loader import load_pregenerated_quizzes, get_section_to_lesson_mapping
from quiz_storage import QuizStorage

st.set_page_config(
    page_title="Take Quiz",
    page_icon="🎯",
    layout="wide"
)

# Initialize session state
if 'quiz_answers' not in st.session_state:
    st.session_state.quiz_answers = {}
if 'quiz_submitted' not in st.session_state:
    st.session_state.quiz_submitted = {}
if 'preloaded_quizzes' not in st.session_state:
    # Load pre-generated quizzes on first run
    st.session_state.preloaded_quizzes = load_pregenerated_quizzes()

st.title("🎯 Take Quiz")

st.markdown("""
Test your knowledge on Geo Browser with interactive multiple choice quizzes.
Select a topic below to begin.
""")

# Get available quizzes (preloaded + any generated ones)
available_quizzes = {}

# Add preloaded quizzes
for section_name, quiz in st.session_state.preloaded_quizzes.items():
    available_quizzes[section_name] = {
        'quiz': quiz,
        'source': 'preloaded'
    }

# Add any dynamically generated quizzes from session
generated = QuizStorage.get_all_quizzes(st.session_state)
for key, data in generated.items():
    lesson_name = data['lesson']
    if lesson_name not in available_quizzes:
        available_quizzes[lesson_name] = {
            'quiz': data['quiz'],
            'source': 'generated'
        }

if not available_quizzes:
    st.warning("No quizzes available. Generate some from the course pages first!")
    st.stop()

# Sidebar - Quiz selection
with st.sidebar:
    st.header("📚 Select Topic")
    
    selected_topic = st.selectbox(
        "Choose a quiz topic:",
        options=list(available_quizzes.keys()),
        index=0
    )
    
    quiz_data = available_quizzes[selected_topic]
    quiz = quiz_data['quiz']
    
    st.markdown("---")
    st.markdown(f"**Questions:** {len(quiz.questions)}")
    st.markdown(f"**Source:** {'Pre-loaded' if quiz_data['source'] == 'preloaded' else 'Generated'}")
    
    # Reset button
    if st.button("🔄 Reset Quiz"):
        if selected_topic in st.session_state.quiz_submitted:
            del st.session_state.quiz_submitted[selected_topic]
        # Clear answers for this topic
        keys_to_delete = [k for k in st.session_state.quiz_answers if k.startswith(f"{selected_topic}_")]
        for k in keys_to_delete:
            del st.session_state.quiz_answers[k]
        st.rerun()

# Main quiz area
st.header(f"📝 {selected_topic}")

quiz = available_quizzes[selected_topic]['quiz']
is_submitted = st.session_state.quiz_submitted.get(selected_topic, False)

if not is_submitted:
    # Quiz form
    with st.form(key=f"quiz_form_{selected_topic}"):
        for i, q in enumerate(quiz.questions):
            st.subheader(f"Question {i + 1}")
            st.markdown(f"**{q.question_text}**")
            
            options = [opt.text for opt in q.options]
            
            answer_key = f"{selected_topic}_q{i}"
            current_answer = st.session_state.quiz_answers.get(answer_key)
            
            choice = st.radio(
                f"Select your answer:",
                options,
                key=f"radio_{selected_topic}_{i}",
                index=None,
                label_visibility="collapsed"
            )
            
            # Store the answer
            if choice:
                st.session_state.quiz_answers[answer_key] = choice
            
            st.markdown("---")
        
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            submitted = st.form_submit_button("📊 Submit Quiz", use_container_width=True)
        
        if submitted:
            st.session_state.quiz_submitted[selected_topic] = True
            st.rerun()

else:
    # Results view
    score = 0
    total = len(quiz.questions)
    
    for i, q in enumerate(quiz.questions):
        answer_key = f"{selected_topic}_q{i}"
        user_answer = st.session_state.quiz_answers.get(answer_key, "No answer")
        
        correct_option = next((opt for opt in q.options if opt.is_correct), None)
        correct_text = correct_option.text if correct_option else ""
        
        is_correct = user_answer == correct_text
        if is_correct:
            score += 1
        
        # Display question with result
        with st.container():
            col1, col2 = st.columns([10, 1])
            with col1:
                st.subheader(f"Question {i + 1}")
            with col2:
                if is_correct:
                    st.markdown("# ✅")
                else:
                    st.markdown("# ❌")
            
            st.markdown(f"**{q.question_text}**")
            
            # Show all options with highlighting
            for opt in q.options:
                if opt.is_correct and user_answer == opt.text:
                    st.success(f"✓ {opt.text} — **Your answer (Correct!)**")
                elif opt.is_correct:
                    st.success(f"✓ {opt.text} — **Correct answer**")
                elif user_answer == opt.text:
                    st.error(f"✗ {opt.text} — **Your answer**")
                else:
                    st.markdown(f"○ {opt.text}")
            
            # Show explanation
            if correct_option and correct_option.explanation:
                with st.expander("📖 Explanation"):
                    st.markdown(correct_option.explanation)
            
            st.markdown("---")
    
    # Final score
    percentage = (score / total) * 100 if total > 0 else 0
    
    st.markdown("## 🏆 Final Results")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Score", f"{score}/{total}")
    with col2:
        st.metric("Percentage", f"{percentage:.1f}%")
    with col3:
        if percentage >= 80:
            st.metric("Grade", "Excellent! 🌟")
        elif percentage >= 60:
            st.metric("Grade", "Good! 👍")
        elif percentage >= 40:
            st.metric("Grade", "Keep trying! 💪")
        else:
            st.metric("Grade", "Review material 📚")
    
    # Progress bar
    st.progress(percentage / 100)
    
    # Retry button
    if st.button("🔄 Try Again", use_container_width=True):
        st.session_state.quiz_submitted[selected_topic] = False
        keys_to_delete = [k for k in st.session_state.quiz_answers if k.startswith(f"{selected_topic}_")]
        for k in keys_to_delete:
            del st.session_state.quiz_answers[k]
        st.rerun()
