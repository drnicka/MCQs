"""
Export & Download Page - Download curated Question Bank
"""

import streamlit as st
import os
from datetime import datetime

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from question_bank import (
    QuestionBank, 
    export_bank_to_json, 
    export_bank_to_csv, 
    export_bank_to_markdown
)

st.set_page_config(
    page_title="Question Bank Export",
    page_icon="�",
    layout="wide"
)

st.title("� Question Bank Export")

st.markdown("""
Download your curated question bank in multiple formats. 
Select questions from the course pages, then return here to export.
""")

# Initialize and get question bank
QuestionBank.init_bank(st.session_state)
questions = QuestionBank.get_all(st.session_state)

if not questions:
    st.warning("⚠️ No questions selected for the question bank!")
    st.markdown("""
    ### How to build your question bank:
    1. Navigate to a **Course** page from the sidebar
    2. Review the pre-generated questions
    3. Click **☐** to select individual questions, or **☑️ Select All** for a lesson
    4. Return here to download your curated question bank
    """)
    
    st.info("💡 **Tip:** Selected questions persist across pages. Build your bank by selecting questions from multiple lessons and courses.")
    st.stop()

# Summary
st.header("📊 Question Bank Summary")

# Group by course and lesson
courses_data = {}
for q_id, q in questions.items():
    if q.course not in courses_data:
        courses_data[q.course] = {}
    if q.lesson not in courses_data[q.course]:
        courses_data[q.course][q.lesson] = []
    courses_data[q.course][q.lesson].append(q)

total_questions = len(questions)
total_courses = len(courses_data)
total_lessons = sum(len(lessons) for lessons in courses_data.values())

col1, col2, col3 = st.columns(3)
col1.metric("Selected Questions", total_questions)
col2.metric("Courses", total_courses)
col3.metric("Lessons", total_lessons)

st.markdown("---")

# Course breakdown
st.subheader("📋 Selected Questions by Course")

for course_name, lessons in courses_data.items():
    with st.expander(f"📚 {course_name}", expanded=True):
        for lesson_name, qs in lessons.items():
            st.markdown(f"**{lesson_name}** — {len(qs)} questions")
            for q in sorted(qs, key=lambda x: x.question_number):
                st.markdown(f"- Q{q.question_number}: {q.question_text[:80]}...")

st.markdown("---")

# Download buttons
st.header("📥 Download Question Bank")

st.markdown("Export your curated questions in a format suitable for ingestion into your application.")

col1, col2, col3 = st.columns(3)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

with col1:
    st.subheader("📄 JSON")
    st.markdown("**Recommended for APIs**")
    st.markdown("Structured format with metadata, ideal for programmatic ingestion.")
    json_data = export_bank_to_json(questions)
    st.download_button(
        label="⬇️ Download JSON",
        data=json_data,
        file_name=f"question_bank_{timestamp}.json",
        mime="application/json",
        use_container_width=True,
        type="primary"
    )

with col2:
    st.subheader("📊 CSV")
    st.markdown("**For Spreadsheets**")
    st.markdown("Import into Excel, Google Sheets, or databases.")
    csv_data = export_bank_to_csv(questions)
    st.download_button(
        label="⬇️ Download CSV",
        data=csv_data,
        file_name=f"question_bank_{timestamp}.csv",
        mime="text/csv",
        use_container_width=True
    )

with col3:
    st.subheader("📝 Markdown")
    st.markdown("**Human Readable**")
    st.markdown("For documentation, review, or manual use.")
    md_data = export_bank_to_markdown(questions)
    st.download_button(
        label="⬇️ Download Markdown",
        data=md_data,
        file_name=f"question_bank_{timestamp}.md",
        mime="text/markdown",
        use_container_width=True
    )

st.markdown("---")

# JSON Schema info
with st.expander("📖 JSON Schema Documentation"):
    st.markdown("""
    The JSON export follows this structure for easy ingestion:
    
    ```json
    {
      "metadata": {
        "exported_at": "ISO timestamp",
        "total_questions": 70,
        "format_version": "1.0"
      },
      "questions": [
        {
          "id": "introduction_to_geo_introduction_to_geo_q1",
          "course": "Introduction to Geo",
          "lesson": "Introduction to Geo",
          "question_text": "What is the primary purpose...",
          "options": {
            "A": "Option A text",
            "B": "Option B text",
            "C": "Option C text",
            "D": "Option D text"
          },
          "correct_answer": {
            "letter": "B",
            "text": "The correct answer text"
          },
          "explanation": "Detailed explanation...",
          "difficulty": "mixed",
          "topic": "Introduction to Geo"
        }
      ]
    }
    ```
    
    **Field descriptions:**
    - `id` — Unique identifier for deduplication
    - `course` — Parent course name
    - `lesson` — Lesson within the course
    - `topic` — Same as lesson (for categorization)
    - `options` — A-D answer choices
    - `correct_answer.letter` — The correct option letter
    - `correct_answer.text` — Full text of correct answer
    """)

st.markdown("---")

# Manage bank
st.header("🗑️ Manage Question Bank")

col1, col2 = st.columns(2)

with col1:
    if st.button("🗑️ Clear Question Bank", type="secondary", use_container_width=True):
        QuestionBank.clear_all(st.session_state)
        st.success("Question bank cleared!")
        st.rerun()

with col2:
    st.markdown(f"*{total_questions} questions currently selected*")
