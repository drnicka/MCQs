"""
MCQ Loader - Parses pre-generated MCQ markdown files and loads them into quiz storage
"""

import re
import os
from dataclasses import dataclass
from typing import Optional
from mcq_generator import Option, Question, Quiz


@dataclass
class ParsedQuestion:
    question_text: str
    options: list[tuple[str, bool]]  # (text, is_correct)
    explanation: str


def parse_mcq_markdown(filepath: str) -> dict[str, list[Question]]:
    """
    Parse an MCQ markdown file and return questions grouped by section.
    
    Returns:
        Dict mapping section name -> list of Question objects
    """
    if not os.path.exists(filepath):
        return {}
    
    with open(filepath, 'r') as f:
        content = f.read()
    
    sections = {}
    
    # Split by section headers (## Section Name)
    section_pattern = r'^## (.+)$'
    section_splits = re.split(section_pattern, content, flags=re.MULTILINE)
    
    # First element is the header content before any section
    # Then alternating: section_name, section_content, section_name, section_content...
    for i in range(1, len(section_splits), 2):
        if i + 1 < len(section_splits):
            section_name = section_splits[i].strip()
            section_content = section_splits[i + 1]
            
            questions = parse_section_questions(section_content)
            if questions:
                sections[section_name] = questions
    
    return sections


def parse_section_questions(content: str) -> list[Question]:
    """Parse questions from a section's content."""
    questions = []
    
    # Split by question headers (### Q1: ...)
    question_pattern = r'### Q\d+:\s*(.+?)(?=### Q\d+:|$)'
    question_blocks = re.findall(question_pattern, content, flags=re.DOTALL)
    
    # Alternative pattern if the above doesn't work
    if not question_blocks:
        question_pattern = r'### Q(\d+):\s*(.+?)(?=### Q\d+:|---\s*$|$)'
        matches = re.findall(question_pattern, content, flags=re.DOTALL)
        question_blocks = [m[1] for m in matches]
    
    for block in question_blocks:
        question = parse_question_block(block)
        if question:
            questions.append(question)
    
    return questions


def parse_question_block(block: str) -> Optional[Question]:
    """Parse a single question block."""
    lines = block.strip().split('\n')
    
    if not lines:
        return None
    
    # First line (or content before options) is the question text
    question_text = ""
    options = []
    explanation = ""
    
    # Find question text (everything before the first option)
    option_start = -1
    for i, line in enumerate(lines):
        if re.match(r'^-\s*\*\*[A-D]\)', line):
            option_start = i
            break
    
    if option_start == -1:
        return None
    
    question_text = ' '.join(lines[:option_start]).strip()
    
    # Parse options
    option_pattern = r'-\s*\*\*([A-D])\)\*\*\s*(.+?)(\s*✓)?$'
    
    for line in lines[option_start:]:
        match = re.match(option_pattern, line.strip())
        if match:
            letter = match.group(1)
            text = match.group(2).strip()
            is_correct = match.group(3) is not None
            options.append(Option(
                text=text,
                is_correct=is_correct,
                explanation=""  # Will be filled later
            ))
    
    if len(options) < 2:
        return None
    
    # Extract explanation from <details> block
    explanation_match = re.search(
        r'\*\*Explanation:\*\*\s*(.+?)(?:</details>|$)',
        block,
        flags=re.DOTALL
    )
    if explanation_match:
        explanation = explanation_match.group(1).strip()
    
    # Update correct option with explanation
    for i, opt in enumerate(options):
        if opt.is_correct:
            options[i] = Option(
                text=opt.text,
                is_correct=True,
                explanation=explanation
            )
    
    return Question(
        question_text=question_text,
        options=options,
        difficulty="mixed",
        topic=""
    )


def load_pregenerated_quizzes(filepath: str = "MCQ_Output_20260129_205312.md") -> dict[str, Quiz]:
    """
    Load pre-generated quizzes from a markdown file.
    
    Returns:
        Dict mapping section name -> Quiz object
    """
    sections = parse_mcq_markdown(filepath)
    
    quizzes = {}
    for section_name, questions in sections.items():
        quizzes[section_name] = Quiz(questions=questions)
    
    return quizzes


def get_section_to_lesson_mapping() -> dict[str, tuple[str, str]]:
    """
    Map section names from the MCQ output to (course, lesson) tuples.
    """
    return {
        "Introduction to Geo": ("Introduction to Geo", "Introduction to Geo"),
        "Spaces": ("Introduction to Geo", "Spaces"),
        "Governance": ("Introduction to Geo", "Governance"),
        "Data & querying": ("Introduction to Geo", "Data & querying"),
        "Ontology": ("Core Principles and Ontology", "Ontology"),
        "Entities & Types": ("Core Principles and Ontology", "Entities & Types"),
        "Properties & Relations": ("Core Principles and Ontology", "Properties & Relations"),
    }


if __name__ == "__main__":
    # Test the parser
    quizzes = load_pregenerated_quizzes()
    for section, quiz in quizzes.items():
        print(f"\n📝 {section}: {len(quiz.questions)} questions")
        if quiz.questions:
            q = quiz.questions[0]
            print(f"   Sample: {q.question_text[:60]}...")
            print(f"   Options: {len(q.options)}")
