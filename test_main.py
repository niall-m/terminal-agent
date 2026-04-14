import io
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest.mock import Mock, patch

from google.genai import types

from call_function import WORKING_DIRECTORY, call_function
from call_function import available_functions
from main import MAX_ITERATIONS, generate_content, main


class GenerateContentTests(unittest.TestCase):
    def test_call_function_returns_unknown_function_error(self):
        function_call = types.FunctionCall(name="nope", args={})

        result = call_function(function_call, verbose=False)

        self.assertTrue(result.parts)
        function_response = result.parts[0].function_response
        self.assertEqual(
            function_response.response,
            {"error": "Unknown function: nope"},
        )

    def test_call_function_injects_working_directory(self):
        function_call = types.FunctionCall(
            name="get_files_info",
            args={"directory": "."},
        )

        with patch("call_function.get_files_info", return_value="ok") as mock_get_files:
            with patch.dict(
                "call_function.FUNCTION_MAP",
                {"get_files_info": mock_get_files},
                clear=False,
            ):
                result = call_function(function_call, verbose=False)

        mock_get_files.assert_called_once_with(
            directory=".",
            working_directory=WORKING_DIRECTORY,
        )
        self.assertEqual(
            result.parts[0].function_response.response,
            {"result": "ok"},
        )

    def test_generate_content_prints_function_calls(self):
        candidate_content = types.Content(
            role="model",
            parts=[types.Part(text="I'll inspect the project.")],
        )
        response = SimpleNamespace(
            usage_metadata=SimpleNamespace(
                prompt_token_count=11,
                candidates_token_count=7,
            ),
            candidates=[SimpleNamespace(content=candidate_content)],
            function_calls=[
                types.FunctionCall(name="get_files_info", args={"directory": "."}),
                types.FunctionCall(name="get_files_info", args={"directory": "pkg"}),
            ],
            text=None,
        )
        client = SimpleNamespace(models=Mock())
        client.models.generate_content.return_value = response
        messages = ["message"]

        def fake_call_function(function_call, verbose=False):
            if verbose:
                print(f"Calling function: {function_call.name}({function_call.args})")
            else:
                print(f" - Calling function: {function_call.name}")

            result = function_call.args["directory"]
            return SimpleNamespace(
                parts=[
                    SimpleNamespace(
                        function_response=SimpleNamespace(response={"result": result})
                    )
                ]
            )

        output = io.StringIO()
        with patch(
            "main.call_function", side_effect=fake_call_function
        ) as mock_call_function:
            with redirect_stdout(output):
                is_done = generate_content(client, messages, verbose=False)

        self.assertEqual(
            output.getvalue(),
            " - Calling function: get_files_info\n"
            " - Calling function: get_files_info\n",
        )
        self.assertFalse(is_done)
        self.assertEqual(mock_call_function.call_count, 2)
        self.assertEqual(messages[1], candidate_content)
        self.assertEqual(messages[2].role, "user")
        self.assertEqual(len(messages[2].parts), 2)

        config = client.models.generate_content.call_args.kwargs["config"]
        self.assertEqual(config.tools, [available_functions])

    def test_generate_content_prints_verbose_function_results(self):
        candidate_content = types.Content(
            role="model",
            parts=[types.Part(text="I'll inspect the project.")],
        )
        response = SimpleNamespace(
            usage_metadata=SimpleNamespace(
                prompt_token_count=11,
                candidates_token_count=7,
            ),
            candidates=[SimpleNamespace(content=candidate_content)],
            function_calls=[
                types.FunctionCall(name="get_files_info", args={"directory": "."}),
            ],
            text=None,
        )
        client = SimpleNamespace(models=Mock())
        client.models.generate_content.return_value = response
        messages = ["message"]

        def fake_call_function(function_call, verbose=False):
            if verbose:
                print(f"Calling function: {function_call.name}({function_call.args})")
            else:
                print(f" - Calling function: {function_call.name}")

            return SimpleNamespace(
                parts=[
                    SimpleNamespace(
                        function_response=SimpleNamespace(response={"result": "root"})
                    )
                ]
            )

        output = io.StringIO()
        with patch(
            "main.call_function", side_effect=fake_call_function
        ) as mock_call_function:
            with redirect_stdout(output):
                is_done = generate_content(client, messages, verbose=True)

        self.assertEqual(
            output.getvalue(),
            "Prompt tokens: 11\n"
            "Response tokens: 7\n"
            "Calling function: get_files_info({'directory': '.'})\n"
            "-> {'result': 'root'}\n",
        )
        self.assertFalse(is_done)
        mock_call_function.assert_called_once_with(
            response.function_calls[0],
            verbose=True,
        )
        self.assertEqual(messages[1], candidate_content)
        self.assertEqual(messages[2].role, "user")

    def test_generate_content_prints_text_response_with_verbose_metadata(self):
        candidate_content = types.Content(
            role="model",
            parts=[types.Part(text="hello from gemini")],
        )
        response = SimpleNamespace(
            usage_metadata=SimpleNamespace(
                prompt_token_count=13,
                candidates_token_count=5,
            ),
            candidates=[SimpleNamespace(content=candidate_content)],
            function_calls=None,
            text="hello from gemini",
        )
        client = SimpleNamespace(models=Mock())
        client.models.generate_content.return_value = response
        messages = ["message"]

        output = io.StringIO()
        with redirect_stdout(output):
            is_done = generate_content(client, messages, verbose=True)

        self.assertEqual(
            output.getvalue(),
            "Prompt tokens: 13\nResponse tokens: 5\nFinal response:\nhello from gemini\n",
        )
        self.assertTrue(is_done)
        self.assertEqual(messages[1], candidate_content)

    def test_main_exits_after_max_iterations_without_final_response(self):
        output = io.StringIO()
        with (
            patch("main.load_dotenv"),
            patch("main.os.environ.get", return_value="test-key"),
        ):
            with patch("main.genai.Client", return_value=SimpleNamespace()):
                with patch(
                    "main.generate_content", return_value=False
                ) as mock_generate:
                    with patch(
                        "argparse.ArgumentParser.parse_args",
                        return_value=SimpleNamespace(
                            user_prompt="inspect the calculator",
                            verbose=False,
                        ),
                    ):
                        with redirect_stdout(output):
                            with self.assertRaises(SystemExit) as exit_context:
                                main()

        self.assertEqual(exit_context.exception.code, 1)
        self.assertEqual(mock_generate.call_count, MAX_ITERATIONS)
        self.assertEqual(
            output.getvalue(),
            f"Agent did not finish within {MAX_ITERATIONS} iterations.\n",
        )


if __name__ == "__main__":
    unittest.main()
