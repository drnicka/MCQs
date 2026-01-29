"""
Content Parser - Extracts courses and lessons from Content.md
Courses are denoted by **Course: Name**
Lessons are denoted by [Lesson Name](notion_url)
"""

import re
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Lesson:
    title: str
    content: str
    
    @property
    def has_content(self) -> bool:
        return len(self.content.strip()) > 200


@dataclass
class Course:
    title: str
    lessons: list[Lesson] = field(default_factory=list)
    
    @property
    def has_content(self) -> bool:
        return any(lesson.has_content for lesson in self.lessons)
    
    @property
    def populated_lessons(self) -> list[Lesson]:
        return [l for l in self.lessons if l.has_content]


def parse_content(content: str) -> list[Course]:
    """
    Parse markdown content into courses and lessons.
    
    Structure:
    - Courses: **Course: Title**
    - Lessons: [Lesson Title](https://www.notion.so/...)
    """
    courses = []
    
    # Pattern for course headers
    course_pattern = r'\*\*Course:\s*([^*]+)\*\*'
    # Pattern for lesson links (Notion URLs)
    lesson_pattern = r'\[([^\]]+)\]\(https://www\.notion\.so/[^\)]+\)'
    
    # Find all course positions
    course_matches = list(re.finditer(course_pattern, content))
    
    for i, course_match in enumerate(course_matches):
        course_title = course_match.group(1).strip()
        course_start = course_match.end()
        
        # Course ends at the next course or end of content
        if i + 1 < len(course_matches):
            course_end = course_matches[i + 1].start()
        else:
            course_end = len(content)
        
        course_content = content[course_start:course_end]
        
        # Find all lessons within this course
        lesson_matches = list(re.finditer(lesson_pattern, course_content))
        lessons = []
        
        for j, lesson_match in enumerate(lesson_matches):
            lesson_title = lesson_match.group(1).strip()
            lesson_start = lesson_match.end()
            
            # Lesson ends at next lesson or end of course content
            if j + 1 < len(lesson_matches):
                lesson_end = lesson_matches[j + 1].start()
            else:
                lesson_end = len(course_content)
            
            lesson_content = course_content[lesson_start:lesson_end].strip()
            lessons.append(Lesson(title=lesson_title, content=lesson_content))
        
        courses.append(Course(title=course_title, lessons=lessons))
    
    return courses


def get_course_by_title(courses: list[Course], title: str) -> Optional[Course]:
    """Find a course by its title (case-insensitive partial match)."""
    title_lower = title.lower()
    for course in courses:
        if title_lower in course.title.lower():
            return course
    return None


def load_content_file(filepath: str = "Content.md") -> list[Course]:
    """Load and parse the content file."""
    try:
        with open(filepath, 'r') as f:
            content = f.read()
        return parse_content(content)
    except FileNotFoundError:
        return []


if __name__ == "__main__":
    # Test the parser
    courses = load_content_file()
    for course in courses:
        print(f"\n📚 {course.title}")
        print(f"   Has content: {course.has_content}")
        for lesson in course.lessons:
            status = "✓" if lesson.has_content else "○"
            print(f"   {status} {lesson.title} ({len(lesson.content)} chars)")
