import tempfile
import unittest
from pathlib import Path

import generate_linux_scripts as generator


class SelectionTests(unittest.TestCase):
    def test_parse_individual_numbers_and_ranges(self):
        self.assertEqual(generator.parse_selection("1, 3-4", 5), [0, 2, 3])

    def test_zero_selects_every_file(self):
        self.assertEqual(generator.parse_selection("0", 3), [0, 1, 2])

    def test_out_of_range_number_is_rejected(self):
        with self.assertRaises(ValueError):
            generator.parse_selection("4", 3)


class CommentFilteringTests(unittest.TestCase):
    def test_only_full_line_comments_are_removed(self):
        source = (
            "# explanation\n"
            "  # indented explanation\n"
            "echo ready\n"
            "echo '# kept inside a command'\n"
        )
        expected = "echo ready\necho '# kept inside a command'\n"
        self.assertEqual(generator.remove_full_line_comments(source), expected)


class ScriptGenerationTests(unittest.TestCase):
    def test_build_script_preserves_commands_and_uses_configured_directory(self):
        original_source_dir = generator.SOURCE_DIR
        try:
            with tempfile.TemporaryDirectory() as temporary_directory:
                source_dir = Path(temporary_directory) / "commands"
                source_dir.mkdir()
                source_file = source_dir / "sample.txt"
                source_file.write_text(
                    "# omitted\necho hello\necho '# preserved'\n",
                    encoding="utf-8",
                )
                generator.SOURCE_DIR = source_dir

                script = generator.build_script(source_file, "~/workspace")

                self.assertTrue(script.startswith("#!/usr/bin/env bash\n"))
                self.assertIn("__generator_configured_dir='~/workspace'", script)
                self.assertIn("echo hello", script)
                self.assertIn("echo '# preserved'", script)
                self.assertNotIn("# omitted", script)
        finally:
            generator.SOURCE_DIR = original_source_dir


if __name__ == "__main__":
    unittest.main()
