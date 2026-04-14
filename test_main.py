import io
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest.mock import Mock, patch

from google.genai import types

from call_function import WORKING_DIRECTORY, call_function
from call_function import available_functions
from main import generate_content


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
        response = SimpleNamespace(
            usage_metadata=SimpleNamespace(
                prompt_token_count=11,
                candidates_token_count=7,
            ),
            function_calls=[
                types.FunctionCall(name="get_files_info", args={"directory": "."}),
                types.FunctionCall(name="get_files_info", args={"directory": "pkg"}),
            ],
            text=None,
        )
        client = SimpleNamespace(models=Mock())
        client.models.generate_content.return_value = response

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
                generate_content(client, ["message"], verbose=False)

        self.assertEqual(
            output.getvalue(),
            " - Calling function: get_files_info\n"
            " - Calling function: get_files_info\n",
        )
        self.assertEqual(mock_call_function.call_count, 2)

        config = client.models.generate_content.call_args.kwargs["config"]
        self.assertEqual(config.tools, [available_functions])

    def test_generate_content_prints_verbose_function_results(self):
        response = SimpleNamespace(
            usage_metadata=SimpleNamespace(
                prompt_token_count=11,
                candidates_token_count=7,
            ),
            function_calls=[
                types.FunctionCall(name="get_files_info", args={"directory": "."}),
            ],
            text=None,
        )
        client = SimpleNamespace(models=Mock())
        client.models.generate_content.return_value = response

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
                generate_content(client, ["message"], verbose=True)

        self.assertEqual(
            output.getvalue(),
            "Prompt tokens: 11\n"
            "Response tokens: 7\n"
            "Calling function: get_files_info({'directory': '.'})\n"
            "-> {'result': 'root'}\n",
        )
        mock_call_function.assert_called_once_with(
            response.function_calls[0],
            verbose=True,
        )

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
            "Prompt tokens: 13\nResponse tokens: 5\nResponse:\nhello from gemini\n",
        )


if __name__ == "__main__":
    unittest.main()
