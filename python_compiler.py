import streamlit as st
import subprocess
import tempfile
import sys
import os
import time
from pathlib import Path

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Python Online Compiler",
    page_icon="🐍",
    layout="wide"
)

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background: #0f172a;
    color: white;
}

header {
    visibility: hidden;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #38bdf8;
}

.subtitle {
    color: #94a3b8;
    font-size: 16px;
}

.editor-box {
    background: #1e293b;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #334155;
}

.output-box {
    background: #020617;
    color: #4ade80;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #334155;
    min-height: 150px;
}

.error-box {
    background: #450a0a;
    color: #fca5a5;
    padding: 15px;
    border-radius: 10px;
}

div.stButton > button {
    background: #0284c7;
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: bold;
    padding: 10px 25px;
}

div.stButton > button:hover {
    background: #0369a1;
    color: white;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SESSION STATE
# ==========================================

DEFAULT_CODE = '''# Welcome to Python Compiler!

print("Hello, World!")

name = input("Enter your name: ")

print("Welcome", name)

'''

if "code" not in st.session_state:
    st.session_state.code = DEFAULT_CODE

if "output" not in st.session_state:
    st.session_state.output = ""

if "error" not in st.session_state:
    st.session_state.error = ""

if "execution_time" not in st.session_state:
    st.session_state.execution_time = 0


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🐍 Python Online Compiler</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Write Python code. Run it. See the magic!</div>',
    unsafe_allow_html=True
)

st.write("")


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("🐍 PYTHON IDE")

st.sidebar.markdown("---")

st.sidebar.subheader("Code Examples")

examples = {

    "Hello World": '''print("Hello, World!")''',

    "Calculator": '''num1 = float(input("Enter first number: "))
num2 = float(input("Enter second number: "))

print("Addition:", num1 + num2)
print("Subtraction:", num1 - num2)
print("Multiplication:", num1 * num2)
print("Division:", num1 / num2 if num2 != 0 else "Cannot divide by zero")
''',

    "Even or Odd": '''number = int(input("Enter a number: "))

if number % 2 == 0:
    print("Even Number")
else:
    print("Odd Number")
''',

    "Multiplication Table": '''number = int(input("Enter number: "))

for i in range(1, 11):
    print(number, "x", i, "=", number * i)
''',

    "Factorial": '''number = int(input("Enter number: "))

factorial = 1

for i in range(1, number + 1):
    factorial *= i

print("Factorial:", factorial)
''',

    "Guessing Game": '''import random

secret = random.randint(1, 10)

guess = int(input("Guess a number between 1 and 10: "))

if guess == secret:
    print("Congratulations! Correct guess.")
else:
    print("Wrong guess!")
    print("The number was:", secret)
''',

    "List Example": '''fruits = ["Apple", "Mango", "Banana", "Orange"]

for fruit in fruits:
    print(fruit)
''',

    "Function Example": '''def greet(name):
    print("Hello", name)

greet("Rehan")
''',

    "Pattern Printing": '''for i in range(1, 6):
    print("*" * i)
''',

    "Student Marks": '''name = input("Enter student name: ")

marks = []

for i in range(3):
    mark = float(input("Enter subject marks: "))
    marks.append(mark)

total = sum(marks)
average = total / len(marks)

print("Student:", name)
print("Total:", total)
print("Average:", average)
'''
}

selected_example = st.sidebar.selectbox(
    "Choose a program",
    list(examples.keys())
)

if st.sidebar.button("Load Example", use_container_width=True):

    st.session_state.code = examples[selected_example]

    st.session_state.output = ""

    st.session_state.error = ""

    st.rerun()


st.sidebar.markdown("---")

st.sidebar.subheader("About")

st.sidebar.info(
    """
    Python Online Compiler

    • Write Python programs

    • Execute Python code

    • View program output

    • Learn Python programming
    """
)


# ==========================================
# MAIN EDITOR
# ==========================================

st.markdown("## 💻 Code Editor")

col1, col2 = st.columns([3, 1])

with col1:

    st.markdown("### main.py")

with col2:

    st.markdown("### Python 3")


code = st.text_area(
    "Write your Python code here:",
    height=400,
    key="code",
    label_visibility="collapsed"
)


# ==========================================
# USER INPUT
# ==========================================

st.markdown("## ⌨️ Program Input")

user_input = st.text_area(
    "Enter input for your program:",
    placeholder="Enter your input here...\nExample:\nRehan\n20",
    height=100
)


# ==========================================
# BUTTONS
# ==========================================

col1, col2, col3 = st.columns([1, 1, 3])

with col1:

    run_button = st.button(
        "▶ Run Code",
        use_container_width=True
    )

with col2:

    clear_button = st.button(
        "🗑 Clear",
        use_container_width=True
    )

with col3:

    st.download_button(
        "⬇ Download Python File",
        data=code,
        file_name="my_program.py",
        mime="text/x-python",
        use_container_width=True
    )


if clear_button:

    st.session_state.code = ""

    st.session_state.output = ""

    st.session_state.error = ""

    st.rerun()


# ==========================================
# EXECUTION ENGINE
# ==========================================

if run_button:

    st.session_state.output = ""

    st.session_state.error = ""

    if not code.strip():

        st.session_state.error = "Please write some Python code first!"

    else:

        try:

            start_time = time.perf_counter()

            # Temporary working directory
            with tempfile.TemporaryDirectory() as temp_dir:

                file_path = Path(temp_dir) / "main.py"

                file_path.write_text(
                    code,
                    encoding="utf-8"
                )

                # Run Python code in a separate process.
                # This is NOT a secure sandbox.
                environment = {
                    "PATH": os.environ.get("PATH", ""),
                    "PYTHONIOENCODING": "utf-8",
                    "PYTHONUTF8": "1"
                }

                result = subprocess.run(
                    [
                        sys.executable,
                        "-I",
                        "-S",
                        str(file_path)
                    ],
                    input=user_input,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=5,
                    cwd=temp_dir,
                    env=environment
                )

                end_time = time.perf_counter()

                st.session_state.execution_time = (
                    end_time - start_time
                )

                output = result.stdout

                error = result.stderr

                # Prevent excessively large output from
                # overwhelming the Streamlit interface.
                if len(output) > 20000:
                    output = output[:20000] + "\n... Output truncated."

                if len(error) > 10000:
                    error = error[:10000] + "\n... Error truncated."

                st.session_state.output = output

                st.session_state.error = error

        except subprocess.TimeoutExpired:

            st.session_state.error = (
                "Execution Time Limit Exceeded!\n"
                "Your program took more than 5 seconds."
            )

        except Exception as e:

            st.session_state.error = str(e)


# ==========================================
# OUTPUT SECTION
# ==========================================

st.markdown("---")

st.markdown("## 📤 Program Output")

if st.session_state.output:

    st.success("Program executed!")

    st.code(
        st.session_state.output,
        language="text"
    )

elif not st.session_state.error:

    st.info("Your program output will appear here.")


# ==========================================
# ERROR SECTION
# ==========================================

if st.session_state.error:

    st.error("Program Error")

    st.code(
        st.session_state.error,
        language="text"
    )


# ==========================================
# EXECUTION TIME
# ==========================================

if st.session_state.execution_time > 0:

    st.metric(
        "Execution Time",
        f"{st.session_state.execution_time:.4f} seconds"
    )


# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    """
    <center>
    <h4 style="color:#38bdf8;">
    🐍 Python Online Compiler
    </h4>
    <p style="color:#94a3b8;">
    Built with Python and Streamlit
    </p>
    </center>
    """,
    unsafe_allow_html=True
)