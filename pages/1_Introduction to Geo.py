"""
Course Page: Introduction to Geo - Question Curation
"""

import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from content_parser import load_content_file, get_course_by_title
from mcq_generator import generate_mcqs
from mcq_loader import load_pregenerated_quizzes
from question_bank import QuestionBank, question_from_quiz
from components import render_bank_status_sidebar, inject_custom_css

COURSE_NAME = "Introduction to Geo"

st.set_page_config(
    page_title=f"Course: {COURSE_NAME}",
    page_icon="🌍",
    layout="wide"
)

# Load pre-generated quizzes
if 'preloaded_quizzes' not in st.session_state:
    st.session_state.preloaded_quizzes = load_pregenerated_quizzes()

# Initialize question bank
QuestionBank.init_bank(st.session_state)

# Inject custom CSS for better formatting
inject_custom_css()

st.title(f"🌍 {COURSE_NAME}")

# Course description and curation guidance
st.info("""
✅ All questions are **selected by default**. Deselect any you don't want, then go to **Export & Download** to download your curated question bank.
""")

st.markdown("---")

# Load content
courses = load_content_file()
course = get_course_by_title(courses, COURSE_NAME)

# Sidebar
with st.sidebar:
    st.header("⚙️ Generate More")
    st.markdown("*Add API key to generate additional questions*")
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        api_key = st.text_input("OpenAI API Key", type="password")
        if api_key:
            os.environ["OPENAI_API_KEY"] = api_key
    else:
        st.success("✅ API Key loaded")
    
    num_questions = st.slider("Questions to generate", 5, 15, 10)
    difficulty = st.selectbox("Difficulty", ["easy", "medium", "hard", "mixed"], index=3)
    
    model = "gpt-4o"
    if os.getenv("OPENAI_API_KEY"):
        try:
            from openai import OpenAI
            client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            models = client.models.list()
            model_names = sorted([m.id for m in models.data if m.id.startswith("gpt")])
            default_idx = model_names.index("gpt-4o") if "gpt-4o" in model_names else 0
            model = st.selectbox("Model", model_names, index=default_idx)
        except:
            model = "gpt-4o"

# Question bank status in sidebar
render_bank_status_sidebar(st.session_state)

if not course:
    st.warning("📄 Content not loaded.")
    st.stop()

# Lesson mapping for this course
LESSON_MAPPING = {
    "Introduction to Geo": "Introduction to Geo",
    "Spaces": "Spaces", 
    "Governance": "Governance",
    "Data & querying": "Data & querying"
}

# Display each lesson
for lesson in course.lessons:
    lesson_key = lesson.title
    preloaded_key = LESSON_MAPPING.get(lesson_key, lesson_key)
    preloaded_quiz = st.session_state.preloaded_quizzes.get(preloaded_key)
    
    # Count selected for this lesson
    if preloaded_quiz:
        selected_count = sum(
            1 for i in range(len(preloaded_quiz.questions))
            if QuestionBank.is_selected(
                st.session_state,
                QuestionBank.get_question_id(COURSE_NAME, lesson_key, i + 1)
            )
        )
        status_icon = "✅" if selected_count == len(preloaded_quiz.questions) else "📝" if selected_count > 0 else "☐"
        header_text = f"{status_icon} {lesson_key} — {selected_count}/{len(preloaded_quiz.questions)} selected"
    else:
        header_text = f"📖 {lesson_key}"
    
    # Clear lesson header
    st.subheader(header_text)
    
    with st.container():
        if not preloaded_quiz:
            st.info("🔜 No pre-generated questions for this lesson.")
            
            # Generate button if API key available
            if os.getenv("OPENAI_API_KEY") and lesson.has_content:
                if st.button(f"Generate Questions", key=f"gen_{lesson_key}"):
                    with st.spinner("Generating..."):
                        quiz = generate_mcqs(lesson.content, num_questions, difficulty, model)
                        if quiz:
                            st.session_state.preloaded_quizzes[preloaded_key] = quiz
                            st.rerun()
            continue
        
        questions = preloaded_quiz.questions
        
        # Auto-select all questions on first load (opt-out workflow)
        QuestionBank.auto_select_lesson(st.session_state, COURSE_NAME, lesson_key, questions, question_from_quiz)
        
        # Select All / Deselect All buttons
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.markdown(f"**{len(questions)} questions available**")
        with col2:
            if st.button("☑️ Select All", key=f"sel_all_{lesson_key}"):
                for i, q in enumerate(questions):
                    bank_q = question_from_quiz(COURSE_NAME, lesson_key, i + 1, q)
                    QuestionBank.add_question(st.session_state, bank_q)
                st.rerun()
        with col3:
            if st.button("☐ Deselect All", key=f"desel_all_{lesson_key}"):
                for i in range(len(questions)):
                    q_id = QuestionBank.get_question_id(COURSE_NAME, lesson_key, i + 1)
                    QuestionBank.remove_question(st.session_state, q_id)
                st.rerun()
        
        st.markdown("---")
        
        # Display each question
        for i, q in enumerate(questions):
            q_num = i + 1
            q_id = QuestionBank.get_question_id(COURSE_NAME, lesson_key, q_num)
            is_selected = QuestionBank.is_selected(st.session_state, q_id)
            
            col1, col2 = st.columns([9, 1])
            
            with col1:
                st.markdown(f'<p class="question-text">Q{q_num}: {q.question_text}</p>', unsafe_allow_html=True)
            
            with col2:
                if is_selected:
                    if st.button("✅", key=f"btn_{q_id}", help="Click to deselect"):
                        QuestionBank.remove_question(st.session_state, q_id)
                        st.rerun()
                else:
                    if st.button("☐", key=f"btn_{q_id}", help="Click to select"):
                        bank_q = question_from_quiz(COURSE_NAME, lesson_key, q_num, q)
                        QuestionBank.add_question(st.session_state, bank_q)
                        st.rerun()
            
            # Show options with larger text
            for j, opt in enumerate(q.options):
                letter = chr(65 + j)
                if opt.is_correct:
                    st.markdown(f'<p class="option-text option-correct">&nbsp;&nbsp;&nbsp;&nbsp;<strong>{letter})</strong> {opt.text} ✓</p>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<p class="option-text">&nbsp;&nbsp;&nbsp;&nbsp;<strong>{letter})</strong> {opt.text}</p>', unsafe_allow_html=True)
            
            # Explanation
            correct_opt = next((o for o in q.options if o.is_correct), None)
            if correct_opt and correct_opt.explanation:
                with st.expander("📖 Explanation", expanded=False):
                    st.markdown(f'<p style="font-size: 1.05rem;">{correct_opt.explanation}</p>', unsafe_allow_html=True)
            
            st.markdown("---")
        
        # Generate more button at bottom
        if os.getenv("OPENAI_API_KEY") and lesson.has_content:
            st.markdown("#### Generate Additional Questions")
            if st.button(f"🔄 Generate {num_questions} More", key=f"gen_more_{lesson_key}"):
                with st.spinner("Generating..."):
                    quiz = generate_mcqs(lesson.content, num_questions, difficulty, model)
                    if quiz:
                        # Append to existing
                        existing = st.session_state.preloaded_quizzes.get(preloaded_key)
                        if existing:
                            existing.questions.extend(quiz.questions)
                        else:
                            st.session_state.preloaded_quizzes[preloaded_key] = quiz
                        st.rerun()
