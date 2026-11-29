"""Prompt construction and Gemini-backed content generation."""

from __future__ import annotations

from typing import Final


MODEL_NAME: Final = "gemini-3.1-flash-lite"
SYSTEM_INSTRUCTION: Final = (
    "You are an expert writing assistant. Follow the requested format and tone, "
    "write original and useful content, and do not invent specific facts or sources."
)

CONTENT_PROMPTS: Final = {
    "Blog post": (
        "Write a polished blog post about the topic below. Give it a compelling "
        "title, a clear introduction, well-organized sections, and a concise "
        "conclusion. Aim for 400-600 words. Use the requested tone and avoid "
        "repetition or unsupported factual claims."
    ),
    "Social media caption": (
        "Write one engaging social media caption about the topic below. Keep it "
        "concise (under 100 words), use a strong opening, and include a natural "
        "call to action when appropriate. Add up to three relevant hashtags only "
        "when they improve the caption."
    ),
}


class ContentGenerationError(RuntimeError):
    """Raised when Gemini cannot return usable generated content."""


def build_prompt(
    topic: str,
    tone: str,
    content_type: str,
    refinement: str | None = None,
    previous_content: str | None = None,
) -> str:
    """Build the type-specific generation prompt, or a refinement prompt."""
    clean_topic = topic.strip()
    clean_tone = tone.strip()
    if not clean_topic:
        raise ValueError("Enter a topic before generating content.")
    if not clean_tone:
        raise ValueError("Choose a tone before generating content.")
    if content_type not in CONTENT_PROMPTS:
        raise ValueError("Choose a supported content type.")

    if refinement is not None:
        instruction = refinement.strip()
        if not instruction:
            raise ValueError("Enter how you would like the content refined.")
        if not previous_content or not previous_content.strip():
            raise ValueError("Generate content before asking to refine it.")
        return (
            f"Refine the following {content_type.lower()} about {clean_topic!r}. "
            f"Keep the overall tone {clean_tone.lower()}, and apply this feedback: "
            f"{instruction}\n\nReturn only the revised content.\n\n"
            f"Current content:\n{previous_content.strip()}"
        )

    return (
        f"{CONTENT_PROMPTS[content_type]}\n\n"
        f"Topic: {clean_topic}\n"
        f"Tone: {clean_tone}\n\n"
        "Return only the finished content."
    )


def count_words(text: str) -> int:
    """Count whitespace-separated words in generated text."""
    return len(text.split())


def generate_content(prompt: str, api_key: str) -> str:
    """Call Gemini Flash-Lite and return its non-empty text response."""
    if not api_key.strip():
        raise ValueError("Add your Gemini API key to generate content.")

    try:
        from google import genai
        from google.genai import errors, types
    except ImportError as error:
        raise ContentGenerationError(
            "The Google GenAI package is missing. Install the project requirements."
        ) from error

    client = genai.Client(api_key=api_key.strip())
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.8,
                max_output_tokens=2048,
            ),
        )
    except errors.APIError as error:
        raise ContentGenerationError(
            f"Gemini could not generate content: {error}"
        ) from error

    content = response.text
    if not content or not content.strip():
        raise ContentGenerationError(
            "Gemini returned an empty response. Please try again."
        )
    return content.strip()
