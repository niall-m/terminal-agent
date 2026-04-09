from functions.get_files_info import get_files_info


def test(working_directory, directory):
    if directory == ".":
        label = "Result for current directory:"
    else:
        label = f"Result for '{directory}' directory:"

    print(label)

    result = get_files_info(working_directory, directory)
    for line in result.splitlines():
        print(f"  {line}")

    print()


if __name__ == "__main__":
    test("calculator", ".")
    test("calculator", "pkg")
    test("calculator", "/bin")
    test("calculator", "../")
