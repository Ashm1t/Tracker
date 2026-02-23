import os
import json
import time
from groq import Groq
from sheets_client import SheetsClient
from dotenv import load_dotenv

load_dotenv()

class GoalAgent:
    def __init__(self):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.sheets = SheetsClient()
        self.model = "llama-3.1-8b-instant"  # Fast, free, lightweight

        # Define tools for Groq function calling (OpenAI-compatible format)
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "add_task",
                    "description": "Adds a new task/goal to the Google Sheet.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_name": {"type": "string", "description": "Name or description of the goal/task"},
                            "assignee": {"type": "string", "description": "Who is responsible for this task", "default": "Unassigned"},
                            "priority": {"type": "string", "enum": ["Low", "Medium", "High"], "description": "Task priority", "default": "Medium"},
                            "status": {"type": "string", "description": "Current status", "default": "To Do"}
                        },
                        "required": ["task_name"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_task",
                    "description": "Updates the status of an existing task in the sheet.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_name": {"type": "string", "description": "The name of the task to update"},
                            "status": {"type": "string", "description": "New status (e.g., 'Done', 'In Progress')"}
                        },
                        "required": ["task_name", "status"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_tasks",
                    "description": "Lists all current goals and tasks from the spreadsheet.",
                    "parameters": {
                        "type": "object",
                        "properties": {}
                    }
                }
            }
        ]

        self.system_prompt = (
            "You are a startup goal tracking assistant. "
            "You help manage tasks and goals in a Google Sheet. "
            "Use the available tools to add, update, or list tasks based on the user's natural language input. "
            "Always use a tool when the user wants to interact with their goals. "
            "Be concise and friendly in your responses."
        )

        self.messages = [{"role": "system", "content": self.system_prompt}]

    # ── Tool implementations ──────────────────────────────────────────

    def _add_task(self, task_name, assignee="Unassigned", priority="Medium", status="To Do"):
        self.sheets.append_row("Sheet1!A:D", [task_name, status, assignee, priority])
        return f"✅ Added task: {task_name} (Assigned to: {assignee}, Priority: {priority})"

    def _update_task(self, task_name, status):
        row_idx = self.sheets.find_row_by_task_name(task_name)
        if row_idx:
            self.sheets.update_row(f"Sheet1!B{row_idx}", [status])
            return f"🔄 Updated '{task_name}' status to: {status}"
        else:
            return f"❌ Task '{task_name}' not found in the sheet."

    def _list_tasks(self):
        values = self.sheets.get_values("Sheet1!A:D")
        if not values or len(values) <= 1:
            return "📭 No tasks found in the sheet."
        
        lines = ["📊 Current Goals:"]
        for row in values:
            if len(row) >= 2:
                task = row[0]
                stat = row[1]
                owner = row[2] if len(row) > 2 else 'N/A'
                lines.append(f"• {task} - [{stat}] (👤 {owner})")
        return "\n".join(lines)

    def _execute_tool(self, tool_name, args):
        if tool_name == "add_task":
            return self._add_task(**args)
        elif tool_name == "update_task":
            return self._update_task(**args)
        elif tool_name == "list_tasks":
            return self._list_tasks()
        return "Unknown tool."

    # ── Main query handler ────────────────────────────────────────────

    def process_query(self, query):
        self.messages.append({"role": "user", "content": query})

        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=self.messages,
                    tools=self.tools,
                    tool_choice="auto",
                    max_tokens=1024
                )

                msg = response.choices[0].message

                # If the model wants to call a tool
                if msg.tool_calls:
                    self.messages.append(msg)
                    results = []
                    for tool_call in msg.tool_calls:
                        fn_name = tool_call.function.name
                        fn_args = json.loads(tool_call.function.arguments)
                        result = self._execute_tool(fn_name, fn_args)
                        results.append(result)
                        self.messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": result
                        })

                    # Get the final response after tool execution
                    final_response = self.client.chat.completions.create(
                        model=self.model,
                        messages=self.messages,
                        max_tokens=1024
                    )
                    reply = final_response.choices[0].message.content
                    self.messages.append({"role": "assistant", "content": reply})
                    return reply
                else:
                    # No tool call, just a text response
                    reply = msg.content
                    self.messages.append({"role": "assistant", "content": reply})
                    return reply

            except Exception as e:
                error_msg = str(e)
                if "429" in error_msg and attempt < max_retries - 1:
                    time.sleep(10 * (attempt + 1))
                    continue
                return f"⚠️ Error: {error_msg}"

        return "⚠️ The API is temporarily busy. Please try again in a minute."
