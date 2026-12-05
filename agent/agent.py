import os
from datetime import datetime
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify
from google import genai
from google.genai import types

# 1. Load environment variables
load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise ValueError("Missing GEMINI_API_KEY! Please save it inside your .env file.")

app = Flask(__name__)

# 2. Define Agent Tools
NOTES_DB = []

def get_current_time() -> str:
    """Returns the current local date and time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def save_note(title: str, content: str) -> str:
    """Saves a new note or reminder with a title and content."""
    NOTES_DB.append({"title": title, "content": content})
    return f"Success: Saved note '{title}'."

def search_notes(keyword: str) -> str:
    """Searches saved notes for a matching keyword in the title or content."""
    matches = [
        f"- {n['title']}: {n['content']}"
        for n in NOTES_DB
        if keyword.lower() in n["title"].lower() or keyword.lower() in n["content"].lower()
    ]
    return "\n".join(matches) if matches else "No matching notes found."

def calculate_expression(expression: str) -> str:
    """Safely evaluates a basic math expression (e.g., '125 * 4.5')."""
    allowed_chars = set("0123456789+-*/(). ")
    if not all(c in allowed_chars for c in expression):
        return "Error: Invalid characters in math expression."
    try:
        return str(eval(expression))
    except Exception as e:
        return f"Error calculating: {e}"

# 3. Initialize Gemini Agent
client = genai.Client(api_key=api_key)

system_prompt = """
You are a reliable, action-oriented AI Agent.
- Always use your tools when you need current time, math calculations, or access to user notes.
- Think step-by-step when chaining multiple tools together.
- Keep your final answers clear, concise, and helpful.
"""

agent_config = types.GenerateContentConfig(
    system_instruction=system_prompt,
    tools=[get_current_time, save_note, search_notes, calculate_expression],
    temperature=0.2,
)

chat_session = client.chats.create(model="gemini-2.5-flash", config=agent_config)

# 4. Flask Routes
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"error": "Message cannot be empty."}), 400

    try:
        response = chat_session.send_message(user_message)
        return jsonify({"reply": response.text})
    except Exception as e:
        return jsonify({"error": f"Agent error: {str(e)}"}), 500

@app.route("/reset", methods=["POST"])
def reset():
    global chat_session
    chat_session = client.chats.create(model="gemini-2.5-flash", config=agent_config)
    return jsonify({"status": "Conversation reset."})

if __name__ == "__main__":
    app.run(debug=True)
