import os
from google.genai import types 
from .config import MAX_CHARS

def get_file_content(working_directory, file_path):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_file_path = os.path.commonpath([working_dir_abs, target_file_path]) == working_dir_abs

        if not valid_target_file_path:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(target_file_path, "r") as f:
            content = f.read(MAX_CHARS)

            if f.read(1):
                content += f'...File "{file_path}" truncated at {MAX_CHARS} characters]'

            return content

    except Exception as error:
        return f"Error: {error}"

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Read the file in a specified file path relative to the working directory. It can only read upto MAX_CHARS, otherwise will be truncated",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to read a file, relative to the working directory",
            ),
        },
    ),
)

