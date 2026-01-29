"""
Question Bank - Manages selected questions for curation and export
"""

import json
import csv
import io
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class BankQuestion:
    """A question selected for the question bank."""
    id: str  # Unique identifier: course_lesson_qN
    course: str
    lesson: str
    question_number: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str = ""
    option_d: str = ""
    correct_answer: str = ""
    correct_letter: str = ""
    explanation: str = ""
    difficulty: str = "mixed"
    topic: str = ""


class QuestionBank:
    """Manages the question bank in session state."""
    
    @staticmethod
    def init_bank(session_state):
        """Initialize the question bank in session state."""
        if 'question_bank' not in session_state:
            session_state.question_bank = {}
        if 'auto_selected_lessons' not in session_state:
            session_state.auto_selected_lessons = set()
    
    @staticmethod
    def get_question_id(course: str, lesson: str, q_num: int) -> str:
        """Generate a unique question ID."""
        return f"{course}_{lesson}_q{q_num}".replace(" ", "_").lower()
    
    @staticmethod
    def add_question(session_state, question: BankQuestion) -> None:
        """Add a question to the bank."""
        QuestionBank.init_bank(session_state)
        session_state.question_bank[question.id] = question
    
    @staticmethod
    def remove_question(session_state, question_id: str) -> None:
        """Remove a question from the bank."""
        QuestionBank.init_bank(session_state)
        if question_id in session_state.question_bank:
            del session_state.question_bank[question_id]
    
    @staticmethod
    def is_selected(session_state, question_id: str) -> bool:
        """Check if a question is in the bank."""
        QuestionBank.init_bank(session_state)
        return question_id in session_state.question_bank
    
    @staticmethod
    def toggle_question(session_state, question: BankQuestion) -> bool:
        """Toggle a question's selection. Returns new state."""
        QuestionBank.init_bank(session_state)
        if question.id in session_state.question_bank:
            del session_state.question_bank[question.id]
            return False
        else:
            session_state.question_bank[question.id] = question
            return True
    
    @staticmethod
    def get_all(session_state) -> dict[str, BankQuestion]:
        """Get all questions in the bank."""
        QuestionBank.init_bank(session_state)
        return session_state.question_bank
    
    @staticmethod
    def get_count(session_state) -> int:
        """Get the number of questions in the bank."""
        QuestionBank.init_bank(session_state)
        return len(session_state.question_bank)
    
    @staticmethod
    def clear_all(session_state) -> None:
        """Clear all questions from the bank."""
        session_state.question_bank = {}
    
    @staticmethod
    def get_lesson_questions(session_state, course: str, lesson: str) -> list[BankQuestion]:
        """Get all selected questions for a specific lesson."""
        QuestionBank.init_bank(session_state)
        prefix = f"{course}_{lesson}".replace(" ", "_").lower()
        return [q for qid, q in session_state.question_bank.items() if qid.startswith(prefix)]
    
    @staticmethod
    def auto_select_lesson(session_state, course: str, lesson: str, questions, question_from_quiz_func) -> bool:
        """Auto-select all questions for a lesson if not already done. Returns True if selection was performed."""
        QuestionBank.init_bank(session_state)
        lesson_key = f"{course}_{lesson}".replace(" ", "_").lower()
        
        if lesson_key in session_state.auto_selected_lessons:
            return False
        
        # Mark as auto-selected
        session_state.auto_selected_lessons.add(lesson_key)
        
        # Add all questions to bank
        for i, q in enumerate(questions):
            bank_q = question_from_quiz_func(course, lesson, i + 1, q)
            QuestionBank.add_question(session_state, bank_q)
        
        return True
    
    @staticmethod
    def auto_select_all_quizzes(session_state, preloaded_quizzes: dict, course_lesson_map: dict, question_from_quiz_func) -> int:
        """Auto-select all questions from all quizzes on app load. Returns count of questions added."""
        QuestionBank.init_bank(session_state)
        
        # Skip if already initialized
        if 'all_questions_initialized' in session_state and session_state.all_questions_initialized:
            return 0
        
        count = 0
        for quiz_key, quiz in preloaded_quizzes.items():
            # Determine course name from mapping or default
            course = course_lesson_map.get(quiz_key, "General")
            lesson = quiz_key
            
            for i, q in enumerate(quiz.questions):
                bank_q = question_from_quiz_func(course, lesson, i + 1, q)
                QuestionBank.add_question(session_state, bank_q)
                count += 1
            
            # Mark lesson as auto-selected
            lesson_key = f"{course}_{lesson}".replace(" ", "_").lower()
            session_state.auto_selected_lessons.add(lesson_key)
        
        session_state.all_questions_initialized = True
        return count


def question_from_quiz(course: str, lesson: str, q_num: int, question) -> BankQuestion:
    """Convert a Quiz Question object to a BankQuestion."""
    options = question.options
    correct_opt = next((o for o in options if o.is_correct), None)
    correct_letter = ""
    
    for i, opt in enumerate(options):
        if opt.is_correct:
            correct_letter = chr(65 + i)
            break
    
    return BankQuestion(
        id=QuestionBank.get_question_id(course, lesson, q_num),
        course=course,
        lesson=lesson,
        question_number=q_num,
        question_text=question.question_text,
        option_a=options[0].text if len(options) > 0 else "",
        option_b=options[1].text if len(options) > 1 else "",
        option_c=options[2].text if len(options) > 2 else "",
        option_d=options[3].text if len(options) > 3 else "",
        correct_answer=correct_opt.text if correct_opt else "",
        correct_letter=correct_letter,
        explanation=correct_opt.explanation if correct_opt else "",
        difficulty=getattr(question, 'difficulty', 'mixed'),
        topic=getattr(question, 'topic', '')
    )


def export_bank_to_json(questions: dict[str, BankQuestion]) -> str:
    """Export question bank to JSON format."""
    export_data = {
        "metadata": {
            "exported_at": datetime.now().isoformat(),
            "total_questions": len(questions),
            "format_version": "1.0"
        },
        "questions": []
    }
    
    for q in questions.values():
        export_data["questions"].append({
            "id": q.id,
            "course": q.course,
            "lesson": q.lesson,
            "question_text": q.question_text,
            "options": {
                "A": q.option_a,
                "B": q.option_b,
                "C": q.option_c,
                "D": q.option_d
            },
            "correct_answer": {
                "letter": q.correct_letter,
                "text": q.correct_answer
            },
            "explanation": q.explanation,
            "difficulty": q.difficulty,
            "topic": q.lesson
        })
    
    return json.dumps(export_data, indent=2)


def export_bank_to_csv(questions: dict[str, BankQuestion]) -> str:
    """Export question bank to CSV format."""
    output = io.StringIO()
    
    fieldnames = [
        'id', 'course', 'lesson', 'question_number', 'question_text',
        'option_a', 'option_b', 'option_c', 'option_d',
        'correct_letter', 'correct_answer', 'explanation', 'difficulty', 'topic'
    ]
    
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    
    for q in questions.values():
        writer.writerow({
            'id': q.id,
            'course': q.course,
            'lesson': q.lesson,
            'question_number': q.question_number,
            'question_text': q.question_text,
            'option_a': q.option_a,
            'option_b': q.option_b,
            'option_c': q.option_c,
            'option_d': q.option_d,
            'correct_letter': q.correct_letter,
            'correct_answer': q.correct_answer,
            'explanation': q.explanation,
            'difficulty': q.difficulty,
            'topic': q.topic
        })
    
    return output.getvalue()


def export_bank_to_markdown(questions: dict[str, BankQuestion]) -> str:
    """Export question bank to Markdown format."""
    lines = [
        "# Curated Question Bank\n",
        f"*Exported on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n",
        f"*Total Questions: {len(questions)}*\n\n",
        "---\n\n"
    ]
    
    # Group by course and lesson
    courses = {}
    for q in questions.values():
        if q.course not in courses:
            courses[q.course] = {}
        if q.lesson not in courses[q.course]:
            courses[q.course][q.lesson] = []
        courses[q.course][q.lesson].append(q)
    
    for course_name, lessons in courses.items():
        lines.append(f"# {course_name}\n\n")
        
        for lesson_name, qs in lessons.items():
            lines.append(f"## {lesson_name}\n\n")
            
            for q in sorted(qs, key=lambda x: x.question_number):
                lines.append(f"### Q{q.question_number}: {q.question_text}\n\n")
                
                options = [
                    ('A', q.option_a),
                    ('B', q.option_b),
                    ('C', q.option_c),
                    ('D', q.option_d)
                ]
                
                for letter, text in options:
                    if text:
                        marker = " ✓" if letter == q.correct_letter else ""
                        lines.append(f"- **{letter})** {text}{marker}\n")
                
                lines.append(f"\n**Correct Answer:** {q.correct_letter}) {q.correct_answer}\n\n")
                
                if q.explanation:
                    lines.append(f"**Explanation:** {q.explanation}\n\n")
                
                lines.append("---\n\n")
    
    return "".join(lines)
