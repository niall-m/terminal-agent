import os


def get_files_info(working_directory, directory="."):
    try:
        working_directory_abs = os.path.abspath(working_directory)
        target_directory_abs = os.path.normpath(
            os.path.join(working_directory_abs, directory)
        )

        if (
            os.path.commonpath([working_directory_abs, target_directory_abs])
            != working_directory_abs
        ):
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(target_directory_abs):
            return f'Error: "{directory}" is not a directory'

        entries = []
        for filename in sorted(os.listdir(target_directory_abs)):
            entry_path = os.path.join(target_directory_abs, filename)
            file_size = os.path.getsize(entry_path)
            is_dir = os.path.isdir(entry_path)
            entries.append(
                f"- {filename}: file_size={file_size} bytes, is_dir={is_dir}"
            )

        return "\n".join(entries)
    except OSError as error:
        return f"Error: {error}"
