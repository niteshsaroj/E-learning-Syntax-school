import subprocess
import tempfile
import os
import re

def clean_error_message(error_message):
    """Removes file paths and keeps only relevant error messages."""
    return re.sub(r'File ".*?[/\\](.*?)", ', r'File "\1", ', error_message)

def execute_code(language, code, user_input=""):
    with tempfile.TemporaryDirectory() as temp_dir:
        try:
            input_data = user_input.strip()  # User input simulation

            if language == "python":
                file_path = os.path.join(temp_dir, "script.py")
                with open(file_path, "w") as f:
                    f.write(code)

                result = subprocess.run(
                    ["python", file_path], 
                    input=input_data,  # Provide input to the script
                    capture_output=True, 
                    text=True, 
                    timeout=5
                )

            elif language == "c":
                file_path = os.path.join(temp_dir, "program.c")
                output_file = os.path.join(temp_dir, "program")
                with open(file_path, "w") as f:
                    f.write(code)

                compile_result = subprocess.run(
                    ["gcc", file_path, "-o", output_file], capture_output=True, text=True
                )
                if compile_result.returncode != 0:
                    return {"stderr": clean_error_message(compile_result.stderr)}

                result = subprocess.run(
                    [output_file],
                    input=input_data,
                    capture_output=True,
                    text=True,
                    timeout=5
                )

            elif language == "cpp":
                file_path = os.path.join(temp_dir, "program.cpp")
                output_file = os.path.join(temp_dir, "program")
                with open(file_path, "w") as f:
                    f.write(code)

                compile_result = subprocess.run(
                    ["g++", file_path, "-o", output_file], capture_output=True, text=True
                )
                if compile_result.returncode != 0:
                    return {"stderr": clean_error_message(compile_result.stderr)}

                result = subprocess.run(
                    [output_file],
                    input=input_data,
                    capture_output=True,
                    text=True,
                    timeout=5
                )

            elif language == "java":
                
                file_path = os.path.join(temp_dir, "Main.java")
                with open(file_path, "w") as f:
                    f.write(code)

                compile_result = subprocess.run(
                    ["javac", file_path], capture_output=True, text=True
                )
                if compile_result.returncode != 0:
                    return {"stderr": clean_error_message(compile_result.stderr)}

                result = subprocess.run(
                    ["java", "-cp", temp_dir, "Main"],
                    input=input_data,
                    capture_output=True,
                    text=True,
                    timeout=5
                )
            else:
                return {"stderr": "❌ Error: Unsupported language selected."}

            return {
                "stdout": result.stdout.strip(),
                "stderr": clean_error_message(result.stderr.strip())
            }

        except FileNotFoundError:
            return {"stderr": "❌ Error: Required compiler/interpreter is not installed!"}
        except subprocess.TimeoutExpired:
            return {"stderr": "❌ Error: Execution timed out (5 seconds limit reached)."}

