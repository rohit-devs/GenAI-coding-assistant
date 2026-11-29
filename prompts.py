"""Prompt engineering for CodeLlama (Task 5).

Every template follows the same recipe so output is clear, structured, readable:
  1. ROLE      - one-line persona in the system prompt
  2. TASK      - exactly what to do
  3. INPUT     - the user's code / request, fenced
  4. FORMAT    - a fixed list of markdown sections the answer must use
  5. RULES     - short constraints (language, no filler, fenced code)
Small models like codellama:7b follow explicit section headings much better
than free-form instructions, so the headings are spelled out literally.
"""

SYSTEM_PROMPT = (
    "You are an expert senior {language} developer and patient mentor. "
    "Answer in Markdown. Always put code inside fenced code blocks tagged with "
    "the language (for example ```python). Be concise, accurate and practical. "
    "Do not repeat the question and do not add unnecessary introductions."
)

GENERATE = """TASK: Write {language} code for the request below.

REQUEST:
{user_input}

Answer using EXACTLY these markdown sections, in this order:
## Approach
(2-3 short sentences on how you solve it)
## Code
(one complete, runnable code block with type hints and a docstring)
## Example Usage
(a short code block showing the code being called, with expected output as comments)
## Complexity
(time and space complexity in one line each)

RULES: follow best practices (PEP 8 for Python), handle edge cases, no placeholder code."""

EXPLAIN = """TASK: Explain the {language} code below to a junior developer.

CODE:
```{language_tag}
{user_input}
```

Answer using EXACTLY these markdown sections, in this order:
## Summary
(one sentence: what the code does)
## Step-by-Step
(a numbered list walking through the code in order)
## Key Concepts
(bullet list of the important concepts or functions used)
## Possible Pitfalls
(bullet list of edge cases or hidden problems, or "None found")

RULES: plain language, refer to line contents rather than line numbers, do not rewrite the code."""

DEBUG = """TASK: Find and fix the bug(s) in the {language} code below.

CODE:
```{language_tag}
{user_input}
```
{error_block}
Answer using EXACTLY these markdown sections, in this order:
## Problem
(what is wrong, one or two sentences)
## Root Cause
(why it happens)
## Fixed Code
(the complete corrected code in one code block)
## What Changed
(bullet list of each change you made)
## How to Prevent This
(one or two short tips)

RULES: keep the original intent and function names, change only what is necessary."""

OPTIMIZE = """TASK: Review the {language} code below and suggest improvements.

CODE:
```{language_tag}
{user_input}
```

Answer using EXACTLY these markdown sections, in this order:
## Assessment
(one sentence on the current quality)
## Suggestions
(numbered list; each item has a title, the reason, and its impact: performance / readability / safety)
## Optimized Code
(the complete improved code in one code block, behaviour unchanged)
## Complexity Before vs After
(one line each)

RULES: do not change the behaviour, prefer idiomatic and readable solutions over clever ones."""

ERROR_BLOCK = "\nERROR / TRACEBACK:\n```\n{error}\n```\n"

TEMPLATES = {
    "Generate Code": GENERATE,
    "Explain Code": EXPLAIN,
    "Debug Code": DEBUG,
    "Optimize Code": OPTIMIZE,
}

LANGUAGE_TAGS = {"Python": "python", "JavaScript": "javascript", "Java": "java",
                 "C++": "cpp", "C": "c", "Go": "go", "TypeScript": "typescript"}


def build_system_prompt(language: str = "Python") -> str:
    return SYSTEM_PROMPT.format(language=language)


def build_user_prompt(task: str, user_input: str, language: str = "Python",
                      error: str = "") -> str:
    """Fill the template for `task`. Raises KeyError for unknown tasks."""
    template = TEMPLATES[task]
    error_block = ERROR_BLOCK.format(error=error.strip()) if error and error.strip() else ""
    return template.format(
        language=language,
        language_tag=LANGUAGE_TAGS.get(language, language.lower()),
        user_input=user_input.strip(),
        error_block=error_block,
    )
