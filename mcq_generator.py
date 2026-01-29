from openai import OpenAI
from pydantic import BaseModel
from typing import List
import json
import os

class Option(BaseModel):
    text: str
    is_correct: bool
    explanation: str

class Question(BaseModel):
    question_text: str
    options: List[Option]
    difficulty: str  # e.g., "easy", "medium", "hard"
    topic: str

class Quiz(BaseModel):
    questions: List[Question]

def generate_mcqs(content: str, num_questions: int = 5, difficulty: str = "mixed", model: str = "gpt-4o") -> Quiz:
    """
    Generate MCQs from the given content using OpenAI API.
    """
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    prompt = f"""
    You are an expert educator creating a high-quality multiple choice test based on the following content.
    The test should have {num_questions} questions.
    The difficulty level should be {difficulty}.
    
    Content:
    {content[:15000]} 
    
    Adhere to these best practices for MCQ creation:
    1.  **Higher-Order Thinking**: Focus on application, analysis, and evaluation rather than simple recall.
    2.  **Plausible Distractors**: Wrong options must be plausible to someone who has not mastered the material. Use common misconceptions.
    3.  **Independence**: Ensure the answer to one question does not provide the answer to another.
    4.  **No "All/None of the Above"**: Avoid using these as options.
    5.  **Positive Phrasing**: Avoid negative stems (e.g., "Which is NOT..."). If unavoidable, capitalize the negative word.
    6.  **Homogeneity**: Keep options similar in length and grammatical structure.
    
    Provide detailed educational explanations for the correct answer, specifically addressing why the distractors are incorrect.
    """

    try:
        completion = client.beta.chat.completions.parse(
            model=model, # Using the selected model
            messages=[
                {"role": "system", "content": "You are a helpful assistant that generates quiz questions."},
                {"role": "user", "content": prompt},
            ],
            response_format=Quiz,
        )

        quiz = completion.choices[0].message.parsed
        return quiz
    except Exception as e:
        print(f"Error generating MCQs: {e}")
        return None
