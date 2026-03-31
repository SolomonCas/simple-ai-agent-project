import os
import subprocess
from google.genai import types 

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_file_path = os.path.commonpath([working_dir_abs, target_file_path]) == working_dir_abs

        if not valid_target_file_path:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file_path]

        if args != None:
            command.extend(args)


        process_result = subprocess.run(command, capture_output=True, text=True, timeout=30)

        if process_result.returncode != 0:
            return f"Process exited with code {process_result.returncode}"

        if process_result.stdout ==None:
            process_result.args.append("No output produced")
        else:
            if process_result.stdout != None:
                process_result.args.append(f"STDOUT: {process_result.stdout}")
            if process_result.stderr != None:
                process_result.args.append(f"STDERR: {process_result.stderr}")

        return process_result.args

    except Exception as e:
        return f"Error: executing Python file {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Can only execute Python file in a specified file path relative to the working directory. It also takes an optional args parameter for the python file to execute",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to execute a Python file, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.STRING,
                description="Optional additional arguments for executing the Python file",
            )
        },
    ),
)

