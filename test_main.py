import io
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest.mock import Mock

from call_function import available_functions
from main import generate_content


class GenerateContentTests(unittest.TestCase):
    def test_generate_content_prints_function_calls(self):
        response = SimpleNamespace(
            usage_metadata=SimpleNamespace(
                prompt_token_count=11,
                candidates_token_count=7,
            ),
            function_calls=[
                SimpleNamespace(name="get_files_info", args={"directory": "."}),
                SimpleNamespace(name="get_files_info", args={"directory": "pkg"}),
            ],
            text=None,
        )
        client = SimpleNamespace(models=Mock())
        client.models.generate_content.return_value = response

        output = io.StringIO()
        with redirect_stdout(output):
            generate_content(client, ["message"], verbose=False)

        self.assertEqual(
            output.getvalue(),
            "Calling function: get_files_info({'directory': '.'})\n"
            "Calling function: get_files_info({'directory': 'pkg'})\n",
        )

        config = client.models.generate_content.call_args.kwargs["config"]
        self.assertEqual(config.tools, [available_functions])

    def test_generate_content_prints_text_response_with_verbose_metadata(self):
        response = SimpleNamespace(
            usage_metadata=SimpleNamespace(
                prompt_token_count=13,
                candidates_token_count=5,
            ),
            function_calls=None,
            text="hello from gemini",
        )
        client = SimpleNamespace(models=Mock())
        client.models.generate_content.return_value = response

        output = io.StringIO()
        with redirect_stdout(output):
            generate_content(client, ["message"], verbose=True)

        self.assertEqual(
            output.getvalue(),
            "Prompt tokens: 13\n"
            "Response tokens: 5\n"
            "Response:\n"
            "hello from gemini\n",
        )


if __name__ == "__main__":
    unittest.main()
