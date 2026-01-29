import streamlit as st
import os
from dotenv import load_dotenv
from question_bank import QuestionBank, question_from_quiz
from mcq_loader import load_pregenerated_quizzes

load_dotenv()

def main():
    st.set_page_config(
        page_title="Geo MCQ Question Bank",
        page_icon="🌍",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Set page name for sidebar
    st.sidebar.markdown("# 🏠 Home")
    
    # Initialize session state
    if 'preloaded_quizzes' not in st.session_state:
        st.session_state.preloaded_quizzes = load_pregenerated_quizzes()
    QuestionBank.init_bank(st.session_state)
    
    # Course-lesson mapping for proper categorization
    COURSE_LESSON_MAP = {
        "Introduction to Geo": "Introduction to Geo",
        "Spaces": "Introduction to Geo",
        "Governance": "Introduction to Geo",
        "Data & querying": "Introduction to Geo",
        "Ontology": "Core Principles and Ontology",
        "Entities & Types": "Core Principles and Ontology",
        "Properties & Relations": "Core Principles and Ontology",
        "Ontology example: Podcasts app": "Core Principles and Ontology",
        "Personal Space & Personal Home": "Interacting with Geo Browser",
        "Add knowledge to Geo": "Interacting with Geo Browser",
        "Entity Pages on Geo": "Interacting with Geo Browser",
        "Data Blocks": "Interacting with Geo Browser",
        "Best Practices & Conventions": "Interacting with Geo Browser",
        "Curator Program Overview": "Introduction to Curator Program",
        "Onboarding": "Introduction to Curator Program",
        "Bounties": "Introduction to Curator Program",
        "Community Calls": "Introduction to Curator Program",
    }
    
    # Auto-select ALL questions on first app load
    QuestionBank.auto_select_all_quizzes(
        st.session_state, 
        st.session_state.preloaded_quizzes, 
        COURSE_LESSON_MAP, 
        question_from_quiz
    )
    
    # Header
    st.title("🌍 Geo Browser Question Bank")
    st.markdown("### MCQ Curation Tool for Course Development")
    
    st.markdown("""
    Welcome to the Geo Browser Question Bank curation tool. This application helps you 
    review, select, and export multiple choice questions for your Geo Browser training course.
    """)
    
    st.markdown("---")
    
    # Quick Stats
    bank_count = QuestionBank.get_count(st.session_state)
    total_preloaded = sum(len(q.questions) for q in st.session_state.preloaded_quizzes.values())
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Pre-generated Questions", total_preloaded)
    with col2:
        st.metric("In Question Bank", bank_count)
    with col3:
        st.metric("Courses Available", 4)
    
    st.markdown("---")
    
    # Navigation Guide
    st.header("📖 How to Use This Tool")
    
    st.markdown("""
    Use the **sidebar** to navigate between pages. Here's what each page does:
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📚 Course Pages")
        st.markdown("""
        **Introduction to Geo** • **Core Principles & Ontology** • **Interacting with Geo** • **Curator Program**
        
        Each course page displays:
        - Pre-generated MCQs organized by lesson
        - Questions are **selected by default** — deselect any you don't want
        - ✅ indicates selected questions, ☐ indicates deselected
        - Use **Select All** / **Deselect All** per lesson
        - Correct answers marked with ✓
        - Expandable explanations for each question
        """)
        
        st.subheader("🎯 Take Quiz")
        st.markdown("""
        Practice mode to test the questions interactively:
        - Select a topic and answer questions
        - Get instant feedback and scoring
        - Review explanations for wrong answers
        """)
    
    with col2:
        st.subheader("📦 Question Bank Export")
        st.markdown("""
        Download your curated questions:
        - View summary of selected questions
        - Export in **JSON**, **CSV**, or **Markdown** format
        - JSON is recommended for API ingestion
        - Clear the bank to start fresh
        """)
        
        st.subheader("📝 About MCQ Paradigm")
        st.markdown("""
        Learn about MCQ best practices:
        - Psychometric paradigm
        - Haladyna's rules for item writing
        - Bloom's taxonomy applications
        """)
        
        st.subheader("⚙️ Generate More (Optional)")
        st.markdown("""
        If you have an OpenAI API key, you can generate additional questions:
        - Enter your API key in the sidebar on course pages
        - Configure difficulty and question count
        - New questions are added to the lesson
        """)
    
    st.markdown("---")
    
    # Workflow
    st.header("🔄 Recommended Workflow")
    
    st.markdown("""
    1. **Review Questions** — Navigate to each course page and review the pre-generated questions
    2. **Deselect Unwanted** — Click ✅ on any question you want to exclude from the final bank
    3. **Export** — Go to Question Bank Export and download in your preferred format
    4. **Integrate** — Use the exported JSON/CSV in your learning management system
    """)
    
    st.markdown("---")
    
    # Footer
    st.info("💡 **Tip:** Questions are automatically selected when you first visit a course page. Simply deselect any questions you don't want to include in the final question bank.")
    
    # Sidebar status
    with st.sidebar:
        st.markdown("---")
        st.header("📦 Question Bank")
        st.metric("Selected Questions", bank_count)
        
        if bank_count > 0:
            st.success("Ready to export!")
            st.page_link("pages/5_Export & Download.py", label="Go to Export →", icon="📥")
        else:
            st.info("Visit course pages to load questions")
    
    # About MCQ Paradigm section at the bottom
    st.markdown("---")
    st.header("📚 About the MCQ Paradigm")
    
    with st.expander("Learn about MCQ best practices", expanded=False):
        st.markdown("""
        ### Philosophy of Assessment
        Multiple Choice Questions (MCQs) are often criticized for testing only rote memorization. 
        However, when constructed according to rigorous scientific standards, they can effectively 
        assess **higher-order thinking skills** such as analysis, evaluation, and synthesis.
        
        This application follows the **Psychometric Paradigm** of assessment, specifically adhering 
        to guidelines established by **Thomas M. Haladyna**, a leading expert in educational measurement.
        
        ---
        
        ### Haladyna's Rules for Best Practice
        
        **Content Concerns**
        - Focus on important content, not trivial details
        - Require higher-order thinking (apply knowledge, analyze information)
        
        **Formatting Concerns**
        - Use positive phrasing (avoid "Which is NOT...")
        - Present one clear problem per question
        
        **Option Generation**
        - Create plausible distractors based on common misconceptions
        - Keep options parallel in structure and length
        - Avoid "All of the above" or "None of the above"
        
        ---
        
        ### Bloom's Taxonomy in MCQs
        
        | 🚫 Avoid: Recall | ✅ Target: Application |
        |------------------|------------------------|
        | "What does CPU stand for?" | "A computer is running slowly when multiple programs are open. Which component is most likely the bottleneck?" |
        | Tests memory only | Requires diagnosing a problem |
        
        ---
        
        *References: Haladyna, T. M., & Rodriguez, M. C. (2013). Developing and validating test items. Routledge.*
        """)

if __name__ == "__main__":
    main()
