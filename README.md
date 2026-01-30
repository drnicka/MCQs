# Geo Browser MCQ Question Bank

A Streamlit-based MCQ curation tool for course development. Pre-generates multiple choice questions from course content and allows you to curate, review, and export them in multiple formats.

## Features

- **170 Pre-generated Questions** across 4 courses and 17 lessons
- **Curation Workflow** — All questions selected by default; deselect unwanted ones
- **Multiple Export Formats** — JSON, CSV, and Markdown
- **Interactive Quiz Mode** — Test yourself with the generated questions
- **AI Generation** — Generate additional questions with your own OpenAI API key (optional)

## Quick Start

### 1. Clone and Install

```bash
# Option A: via gh (recommended)
gh repo clone drnicka/MCQs
cd MCQs

# Option B: plain git
# git clone https://github.com/drnicka/MCQs.git
# cd MCQs

python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run the App

```bash
streamlit run Home.py
```

The app will open at `http://localhost:8501`

### 3. Export Questions

1. All 170 questions are **pre-selected** when you open the app
2. Navigate to **Export & Download** in the sidebar
3. Download in your preferred format (JSON recommended for API integration)

## Optional: Generate Additional Questions

To generate more questions using OpenAI:

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Add your OpenAI API key to `.env`:
   ```
   OPENAI_API_KEY=your_api_key_here
   ```

3. Restart the app — generation controls will appear on course pages

## Project Structure

```
├── Home.py                 # Main app entry point
├── Content.md              # Source course content
├── MCQ_Output_*.md         # Pre-generated questions
├── pages/
│   ├── 1_Introduction to Geo.py
│   ├── 2_Core Principles.py
│   ├── 3_Interacting with Geo.py
│   ├── 4_Curator Program.py
│   ├── 5_Export & Download.py
│   └── 6_Take Quiz.py
├── components.py           # Shared UI components
├── question_bank.py        # Question selection & export logic
├── mcq_generator.py        # OpenAI MCQ generation
├── mcq_loader.py           # Load pre-generated questions
└── content_parser.py       # Parse course content
```

## Courses & Question Counts

| Course | Lessons | Questions |
|--------|---------|-----------|
| Introduction to Geo | 4 | 40 |
| Core Principles & Ontology | 4 | 40 |
| Interacting with Geo Browser | 5 | 50 |
| Introduction to Curator Program | 4 | 40 |
| **Total** | **17** | **170** |

## Export Formats

### JSON (Recommended)
```json
{
  "metadata": { "total_questions": 170 },
  "questions": [
    {
      "id": "introduction_to_geo_spaces_q1",
      "course": "Introduction to Geo",
      "lesson": "Spaces",
      "question_text": "...",
      "options": { "A": "...", "B": "...", "C": "...", "D": "..." },
      "correct_answer": { "letter": "B", "text": "..." },
      "explanation": "..."
    }
  ]
}
```

### CSV
Flat format with all fields as columns — suitable for spreadsheets.

### Markdown
Human-readable format with collapsible answers — suitable for documentation.

## License

MIT
