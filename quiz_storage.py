"""
Quiz Storage - Manages generated quiz data and export functionality
"""

import json
import csv
import io
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class QuizStorage:
    """Stores and manages quiz data in session state."""
    
    @staticmethod
    def get_quiz_key(course: str, lesson: str) -> str:
        """Generate a unique key for storing quiz data."""
        return f"quiz_{course}_{lesson}".replace(" ", "_").lower()
    
    @staticmethod
    def store_quiz(session_state, course: str, lesson: str, quiz) -> None:
        """Store a quiz in session state."""
        if 'generated_quizzes' not in session_state:
            session_state.generated_quizzes = {}
        
        key = QuizStorage.get_quiz_key(course, lesson)
        session_state.generated_quizzes[key] = {
            'course': course,
            'lesson': lesson,
            'quiz': quiz,
            'generated_at': datetime.now().isoformat()
        }
    
    @staticmethod
    def get_quiz(session_state, course: str, lesson: str):
        """Retrieve a stored quiz."""
        if 'generated_quizzes' not in session_state:
            return None
        key = QuizStorage.get_quiz_key(course, lesson)
        data = session_state.generated_quizzes.get(key)
        return data['quiz'] if data else None
    
    @staticmethod
    def get_all_quizzes(session_state) -> dict:
        """Get all stored quizzes."""
        if 'generated_quizzes' not in session_state:
            return {}
        return session_state.generated_quizzes
    
    @staticmethod
    def clear_all(session_state) -> None:
        """Clear all stored quizzes."""
        session_state.generated_quizzes = {}


def quiz_to_dict(quiz) -> list[dict]:
    """Convert a Quiz object to a list of dictionaries."""
    if not quiz or not quiz.questions:
        return []
    
    result = []
    for i, q in enumerate(quiz.questions, 1):
        correct_opt = next((o for o in q.options if o.is_correct), None)
        
        question_dict = {
            'question_number': i,
            'question_text': q.question_text,
            'difficulty': q.difficulty,
            'topic': q.topic,
            'correct_answer': correct_opt.text if correct_opt else '',
            'explanation': correct_opt.explanation if correct_opt else '',
        }
        
        # Add options
        for j, opt in enumerate(q.options):
            letter = chr(65 + j)
            question_dict[f'option_{letter}'] = opt.text
            question_dict[f'option_{letter}_correct'] = opt.is_correct
        
        result.append(question_dict)
    
    return result


def export_to_json(quizzes: dict) -> str:
    """Export all quizzes to JSON format."""
    export_data = []
    
    for key, data in quizzes.items():
        quiz = data['quiz']
        if quiz:
            export_data.append({
                'course': data['course'],
                'lesson': data['lesson'],
                'generated_at': data['generated_at'],
                'questions': quiz_to_dict(quiz)
            })
    
    return json.dumps(export_data, indent=2)


def export_to_csv(quizzes: dict) -> str:
    """Export all quizzes to CSV format."""
    output = io.StringIO()
    
    fieldnames = [
        'course', 'lesson', 'question_number', 'question_text', 
        'difficulty', 'topic', 'option_A', 'option_B', 'option_C', 'option_D',
        'correct_answer', 'explanation'
    ]
    
    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction='ignore')
    writer.writeheader()
    
    for key, data in quizzes.items():
        quiz = data['quiz']
        if quiz:
            for q_dict in quiz_to_dict(quiz):
                q_dict['course'] = data['course']
                q_dict['lesson'] = data['lesson']
                writer.writerow(q_dict)
    
    return output.getvalue()


def export_to_markdown(quizzes: dict) -> str:
    """Export all quizzes to Markdown format."""
    lines = [
        "# Generated MCQ Quiz\n",
        f"*Exported on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n\n",
        "---\n\n"
    ]
    
    # Group by course
    courses = {}
    for key, data in quizzes.items():
        course = data['course']
        if course not in courses:
            courses[course] = []
        courses[course].append(data)
    
    for course_name, lessons_data in courses.items():
        lines.append(f"# {course_name}\n\n")
        
        for data in lessons_data:
            quiz = data['quiz']
            if not quiz or not quiz.questions:
                continue
                
            lines.append(f"## {data['lesson']}\n\n")
            
            for i, q in enumerate(quiz.questions, 1):
                lines.append(f"### Q{i}: {q.question_text}\n\n")
                
                for j, opt in enumerate(q.options):
                    letter = chr(65 + j)
                    marker = " ✓" if opt.is_correct else ""
                    lines.append(f"- **{letter})** {opt.text}{marker}\n")
                
                lines.append("\n")
                
                correct_opt = next((o for o in q.options if o.is_correct), None)
                if correct_opt:
                    lines.append("<details>\n<summary>Show Answer</summary>\n\n")
                    lines.append(f"**Correct Answer:** {correct_opt.text}\n\n")
                    lines.append(f"**Explanation:** {correct_opt.explanation}\n\n")
                    lines.append("</details>\n\n")
                
                lines.append("---\n\n")
    
    return "".join(lines)
