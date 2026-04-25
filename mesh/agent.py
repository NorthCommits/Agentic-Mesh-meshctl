import os
from openai import OpenAI
from mesh.logger import log_message, log_response, log_error, log_system
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")

MAX_REACT_STEPS = 6  # max think/act cycles per agent turn

REACT_INSTRUCTION = """
You are an agent in a non-linear agentic mesh. You reason and act using the ReAct framework.

You have access to the following actions:
- route(agent, message) — send a message to another agent in the mesh
- finish(message)       — you are done, return your final output

Available agents you can route to:
- researcher  : searches the web and produces factual research findings
- writer      : writes polished, structured drafts from research
- critic      : reviews drafts, identifies weaknesses, suggests improvements
- orchestrator: receives the final approved output and concludes the mesh run

At every step you MUST follow this exact format:

Thought: <your reasoning about what to do next>
Action: <route(agent, message) OR finish(message)>
Observation: <result of the action — filled in by the mesh>

Rules:
- Always start with a Thought
- Never skip the Action line
- Never call an agent that sent you the current message (no immediate ping-pong)
- Only call finish() when your output is complete and needs no further review
- Be decisive — do not overthink
"""


def parse_action(action_line: str):
    """
    Parses:
      route(writer, here is the draft...)
      finish(here is the final output...)
    Returns ("route", agent, message) or ("finish", message)
    """
    action_line = action_line.strip()

    if action_line.startswith("route("):
        inner = action_line[len("route("):]
        if inner.endswith(")"):
            inner = inner[:-1]
        comma_idx = inner.index(",")
        agent = inner[:comma_idx].strip().lower()
        message = inner[comma_idx + 1:].strip()
        return ("route", agent, message)

    elif action_line.startswith("finish("):
        inner = action_line[len("finish("):]
        if inner.endswith(")"):
            inner = inner[:-1]
        return ("finish", inner.strip())

    return (None, None, None)


class Agent:
    def __init__(self, name: str, role: str, system_prompt: str):
        self.name = name
        self.role = role
        self.system_prompt = system_prompt
        self.memory = []

    def receive(self, sender: str, message: str) -> tuple[str, str, str]:
        """
        Runs a ReAct loop.
        Returns (action_type, target_agent_or_none, final_message)
        """
        log_message(sender, self.name, message)

        # build the initial user turn
        user_turn = f"[From {sender.upper()}]: {message}\n\nBegin your ReAct loop."

        self.memory.append({"role": "user", "content": user_turn})

        full_system = self.system_prompt + "\n\n" + REACT_INSTRUCTION

        for step in range(MAX_REACT_STEPS):
            log_system(f"{self.name.upper()} ReAct step {step + 1}")

            try:
                response = client.chat.completions.create(
                    model=MODEL,
                    messages=[
                        {"role": "system", "content": full_system},
                        *self.memory
                    ]
                )
                reply = response.choices[0].message.content
                self.memory.append({"role": "assistant", "content": reply})

                log_response(self.name, reply)

                # parse thought / action from reply
                action_line = ""
                for line in reply.splitlines():
                    if line.strip().startswith("Action:"):
                        action_line = line.strip().replace("Action:", "").strip()
                        break

                if not action_line:
                    log_error(f"{self.name.upper()} did not produce an Action line. Retrying.")
                    self.memory.append({
                        "role": "user",
                        "content": "You did not include an Action line. Please continue your ReAct loop with Thought: and Action:."
                    })
                    continue

                parsed = parse_action(action_line)
                action_type = parsed[0]

                if action_type == "route":
                    _, target, outgoing_message = parsed
                    # inject observation back into memory
                    self.memory.append({
                        "role": "user",
                        "content": f"Observation: Message routed to {target.upper()}. Awaiting their response."
                    })
                    return ("route", target, outgoing_message)

                elif action_type == "finish":
                    _, final_message = parsed[0], parsed[1] if len(parsed) > 1 else ""
                    # handle finish tuple correctly
                    final_message = parsed[1] if action_type == "finish" else ""
                    return ("finish", None, final_message)

                else:
                    log_error(f"{self.name.upper()} produced an unrecognised action: {action_line}")
                    self.memory.append({
                        "role": "user",
                        "content": f"Observation: Unrecognised action '{action_line}'. Use route(agent, message) or finish(message)."
                    })

            except Exception as e:
                log_error(f"{self.name} failed at ReAct step {step + 1}: {str(e)}")
                return ("finish", None, f"[{self.name}] encountered an error: {str(e)}")

        log_error(f"{self.name.upper()} exhausted MAX_REACT_STEPS without finishing.")
        return ("finish", None, f"[{self.name}] could not complete within {MAX_REACT_STEPS} steps.")

    def reset(self):
        self.memory = []