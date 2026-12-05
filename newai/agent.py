from datetime import datetime
import os
import ollama

# Use your max local coding model (0 API cost, 100% offline)
MODEL_NAME = "huihui_ai/Qwen3.8-abliterated"


# ==========================================
# 1. DEFINE YOUR AGENT'S TOOLS (FUNCTIONS)
# ==========================================
def get_current_time() -> str:
  """Returns the current local date and time."""
  return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def calculate_math(expression: str) -> str:
  """Evaluates a math expression (e.g., '1500 * 0.15' for profit margins)."""
  try:
    # Restricts eval to basic math characters for safety
    allowed = set("0123456789+-*/(). ")
    if not all(char in allowed for char in expression):
      return "Error: Invalid characters in math expression."
    return str(eval(expression))
  except Exception as e:
    return f"Math Error: {e}"


def save_code_to_file(filename: str, code_content: str) -> str:
  """Saves generated code directly into a file on your PC."""
  try:
    with open(filename, "w", encoding="utf-8") as f:
      f.write(code_content)
    return f"Success: Saved code to {os.path.abspath(filename)}"
  except Exception as e:
    return f"File Error: {e}"


# Register your tools so the agent can look them up by name
AVAILABLE_TOOLS = {
    "get_current_time": get_current_time,
    "calculate_math": calculate_math,
    "save_code_to_file": save_code_to_file,
}


# ==========================================
# 2. MAIN OFFLINE AGENT LOOP
# ==========================================
def run_agent():
  print(f"--- Local AI Agent Online ({MODEL_NAME}) | Cost: $0.00 ---")
  print("Type 'exit' to quit.\n")

  # System prompt tells the agent its role and keeps answers practical
  messages = [{
      "role": "system",
      "content": (
          "You are an expert offline Python coding assistant. Use your tools"
          " when asked to calculate numbers, check the time, or save code"
          " directly to a file."
      ),
  }]

  while True:
    user_input = input("You: ").strip()
    if user_input.lower() in ["exit", "quit"]:
      print("Shutting down agent...")
      break
    if not user_input:
      continue

    messages.append({"role": "user", "content": user_input})

    # Step A: Send conversation + tools to your local qwen3-coder model
    response = ollama.chat(
        model=MODEL_NAME,
        messages=messages,
        tools=list(AVAILABLE_TOOLS.values()),
    )

    # Step B: Loop while the agent decides it needs to run Python tools
    while response.message.tool_calls:
      messages.append(response.message)

      for tool_call in response.message.tool_calls:
        func_name = tool_call.function.name
        func_args = tool_call.function.arguments

        print(f"  [Executing Tool -> {func_name}({func_args})]")

        if func_name in AVAILABLE_TOOLS:
          tool_result = AVAILABLE_TOOLS[func_name](**func_args)
        else:
          tool_result = f"Error: Tool '{func_name}' not found."

        # Feed the tool output back to the model
        messages.append({
            "role": "tool",
            "content": str(tool_result),
        })

      # Ask the model to continue now that it has the tool results
      response = ollama.chat(
          model=MODEL_NAME,
          messages=messages,
          tools=list(AVAILABLE_TOOLS.values()),
      )

    # Step C: Print and save the final answer
    reply = response.message.content
    print(f"\nAgent:\n{reply}\n")
    messages.append({"role": "assistant", "content": reply})


if __name__ == "__main__":
  run_agent()
