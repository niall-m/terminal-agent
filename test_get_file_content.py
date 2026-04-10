from config import MAX_CHARS
from functions.get_file_content import get_file_content


def test(working_directory, file_path):
    print(f"Result for file_path '{file_path}':")
    result = get_file_content(working_directory, file_path)

    if file_path == "lorem.txt":
        truncation_message = (
            f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
        )
        print(f"Length: {len(result)}")
        print(f"Ends with truncation message: {result.endswith(truncation_message)}")
    else:
        print(result)
    print()


if __name__ == "__main__":
    test("calculator", "lorem.txt")
    test("calculator", "main.py")
    test("calculator", "pkg/calculator.py")
    test("calculator", "/bin/cat")
    test("calculator", "pkg/does_not_exist.py")
