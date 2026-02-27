import os
import sys
import traceback
from io import StringIO
from typing import List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from google import genai



# =========================
# FastAPI App Setup
# =========================

app = FastAPI()

# Enable CORS (Required)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================
# Request / Response Models
# =========================

class CodeRequest(BaseModel):
    code: str


class CodeResponse(BaseModel):
    error: List[int]
    result: str

# =========================
# Tool Function
# =========================

def execute_python_code(code: str) -> dict:
    """
    Execute Python code and return exact output.

    Returns:
        {
            "success": bool,
            "output": str
        }
    """
    old_stdout = sys.stdout
    sys.stdout = StringIO()

    try:
        exec(code)
        output = sys.stdout.getvalue()
        return {"success": True, "output": output}

    except Exception:
        output = traceback.format_exc()
        return {"success": False, "output": output}

    finally:
        sys.stdout = old_stdout


# =========================
# AI Error Analyzer
# =========================

import re

import re

def analyze_error_with_ai(code: str, tb: str) -> List[int]:
    """
    Extract only the user code error line from traceback.
    """

    matches = re.findall(r'File "<string>", line (\d+)', tb)

    return [int(num) for num in matches]

# =========================
# API Endpoint
# =========================

@app.post("/code-interpreter", response_model=CodeResponse)
def code_interpreter(request: CodeRequest):
    execution = execute_python_code(request.code)

    # ✅ If success → return exact output
    if execution["success"]:
        return CodeResponse(
            error=[],
            result=execution["output"]
        )

    # ❌ If error → call AI
    try:
        error_lines = analyze_error_with_ai(
            request.code,
            execution["output"]
        )
    except Exception as e:
        print("Gemini Error:", e)
        error_lines = []

    return CodeResponse(
        error=error_lines,
        result=execution["output"]
    )