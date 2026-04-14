import os

from google.genai import types
from config import MAX_CHARS


def get_file_content(working_directory, file_path):
    try:
        working_directory_abs = os.path.abspath(working_directory)
        file_path_abs = os.path.normpath(os.path.join(working_directory_abs, file_path))
        if (
            os.path.commonpath([working_directory_abs, file_path_abs])
            != working_directory_abs
        ):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(file_path_abs):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(file_path_abs, "r", encoding="utf-8") as f:
            content = f.read(MAX_CHARS)
            if f.read(1):
                content += (
                    f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
                )

        return content
    except Exception as error:
        return f"Error: {error}"


schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads a file at a specified file path relative to the working directory, returning the file contents",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to read a file's contents from, relative to the working directory (default is the working directory itself)",
            ),
        },
        required=["file_path"],
    ),
)
