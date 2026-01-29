"""
Shared UI Components for the MCQ Curation App
"""

import streamlit as st
from question_bank import QuestionBank, BankQuestion, question_from_quiz


def inject_custom_css():
    """Inject custom CSS for better question formatting."""
    st.markdown("""
    <style>
    /* Question text - bold, larger, high contrast */
    .question-text {
        font-size: 1.3rem;
        font-weight: 700;
        line-height: 1.5;
        margin-bottom: 0.75rem;
        color: #ffffff;
        background-color: #2c3e50;
        padding: 0.75rem 1rem;
        border-radius: 6px;
        margin-top: 0.5rem;
    }
    
    /* Option styling - slightly smaller than questions */
    .option-text {
        font-size: 1.05rem;
        line-height: 1.6;
        padding: 0.4rem 0;
        margin-left: 1rem;
        color: inherit;
    }
    
    .option-correct {
        color: #27ae60;
        font-weight: 600;
    }
    
    /* Lesson header */
    .lesson-header {
        font-size: 1.4rem;
        font-weight: 600;
        margin-top: 1.5rem;
    }
    </style>
    """, unsafe_allow_html=True)


def render_question_review(
    course: str,
    lesson: str,
    quiz,
    session_state,
    show_generate_button: bool = True
) -> None:
    """
    Render questions for review with selection checkboxes.
    
    Args:
        course: Course name
        lesson: Lesson name
        quiz: Quiz object with questions
        session_state: Streamlit session state
        show_generate_button: Whether to show generate more button
    """
    if not quiz or not quiz.questions:
        st.info("No questions available for this lesson.")
        return
    
    questions = quiz.questions
    num_questions = len(questions)
    
    # Count how many are selected
    selected_count = sum(
        1 for i in range(num_questions)
        if QuestionBank.is_selected(
            session_state,
            QuestionBank.get_question_id(course, lesson, i + 1)
        )
    )
    
    # Header with select all
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.markdown(f"**{num_questions} questions** • {selected_count} selected for bank")
    
    with col2:
        if st.button(f"☑️ Select All", key=f"select_all_{course}_{lesson}"):
            for i, q in enumerate(questions):
                bank_q = question_from_quiz(course, lesson, i + 1, q)
                if not QuestionBank.is_selected(session_state, bank_q.id):
                    QuestionBank.add_question(session_state, bank_q)
            st.rerun()
    
    with col3:
        if st.button(f"☐ Deselect All", key=f"deselect_all_{course}_{lesson}"):
            for i in range(num_questions):
                q_id = QuestionBank.get_question_id(course, lesson, i + 1)
                QuestionBank.remove_question(session_state, q_id)
            st.rerun()
    
    st.markdown("---")
    
    # Render each question with improved formatting
    for i, q in enumerate(questions):
        q_num = i + 1
        q_id = QuestionBank.get_question_id(course, lesson, q_num)
        is_selected = QuestionBank.is_selected(session_state, q_id)
        
        # Question container
        with st.container():
            # Question header with checkbox
            col1, col2 = st.columns([9, 1])
            
            with col1:
                st.markdown(f'<p class="question-text">Q{q_num}: {q.question_text}</p>', unsafe_allow_html=True)
            
            with col2:
                if is_selected:
                    if st.button("✅", key=f"toggle_{q_id}", help="Click to deselect"):
                        QuestionBank.remove_question(session_state, q_id)
                        st.rerun()
                else:
                    if st.button("☐", key=f"toggle_{q_id}", help="Click to select"):
                        bank_q = question_from_quiz(course, lesson, q_num, q)
                        QuestionBank.add_question(session_state, bank_q)
                        st.rerun()
            
            # Options with larger text
            for j, opt in enumerate(q.options):
                letter = chr(65 + j)
                if opt.is_correct:
                    st.markdown(f'<p class="option-text option-correct">&nbsp;&nbsp;&nbsp;&nbsp;<strong>{letter})</strong> {opt.text} ✓</p>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<p class="option-text">&nbsp;&nbsp;&nbsp;&nbsp;<strong>{letter})</strong> {opt.text}</p>', unsafe_allow_html=True)
            
            # Explanation
            correct_opt = next((o for o in q.options if o.is_correct), None)
            if correct_opt and correct_opt.explanation:
                with st.expander("📖 View Explanation"):
                    st.markdown(f'<p style="font-size: 1.05rem;">{correct_opt.explanation}</p>', unsafe_allow_html=True)
            
            st.markdown("---")


def render_bank_status_sidebar(session_state) -> None:
    """Render the question bank status in the sidebar."""
    count = QuestionBank.get_count(session_state)
    
    st.sidebar.markdown("---")
    st.sidebar.header("📦 Question Bank")
    st.sidebar.metric("Selected Questions", count)
    
    if count > 0:
        st.sidebar.markdown("[Go to Export Page →](Export_Download)")
        
        if st.sidebar.button("🗑️ Clear Bank"):
            QuestionBank.clear_all(session_state)
            st.rerun()
