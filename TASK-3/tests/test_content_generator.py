import unittest

from content_generator import CONTENT_PROMPTS, build_prompt, count_words


class BuildPromptTests(unittest.TestCase):
    def test_blog_prompt_includes_topic_tone_and_blog_template(self):
        prompt = build_prompt("  urban gardens  ", "Friendly", "Blog post")

        self.assertIn(CONTENT_PROMPTS["Blog post"], prompt)
        self.assertIn("Topic: urban gardens", prompt)
        self.assertIn("Tone: Friendly", prompt)

    def test_caption_prompt_uses_caption_template(self):
        prompt = build_prompt("New bakery", "Playful", "Social media caption")

        self.assertIn(CONTENT_PROMPTS["Social media caption"], prompt)

    def test_refinement_includes_feedback_and_previous_output(self):
        prompt = build_prompt(
            "New bakery",
            "Friendly",
            "Social media caption",
            refinement="Make the call to action clearer",
            previous_content="A new bakery is opening!",
        )

        self.assertIn("Make the call to action clearer", prompt)
        self.assertIn("A new bakery is opening!", prompt)

    def test_empty_topic_and_unsupported_content_type_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "Enter a topic"):
            build_prompt("  ", "Friendly", "Blog post")
        with self.assertRaisesRegex(ValueError, "supported content type"):
            build_prompt("A topic", "Friendly", "Press release")

    def test_refinement_requires_feedback_and_existing_content(self):
        with self.assertRaisesRegex(ValueError, "how you would like"):
            build_prompt(
                "A topic",
                "Friendly",
                "Blog post",
                refinement=" ",
                previous_content="Draft",
            )
        with self.assertRaisesRegex(ValueError, "Generate content"):
            build_prompt(
                "A topic",
                "Friendly",
                "Blog post",
                refinement="Shorten it",
                previous_content=" ",
            )

    def test_word_count_uses_whitespace_separated_words(self):
        self.assertEqual(count_words("A  small\nidea"), 3)
        self.assertEqual(count_words(""), 0)


if __name__ == "__main__":
    unittest.main()
