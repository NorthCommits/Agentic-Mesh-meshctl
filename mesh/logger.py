import datetime

COLORS = {
    "reset": "\033[0m",
    "bold": "\033[1m",
    "cyan": "\033[96m",
    "green": "\033[92m",
    "yellow": "\033[93m",
    "red": "\033[91m",
    "magenta": "\033[95m",
    "white": "\033[97m",
    "dim": "\033[2m",
}

AGENT_COLORS = {
    "orchestrator": "\033[96m",   # cyan
    "researcher":   "\033[92m",   # green
    "writer":       "\033[93m",   # yellow
    "critic":       "\033[95m",   # magenta
}

def _timestamp():
    return datetime.datetime.now().strftime("%H:%M:%S")

def _agent_color(agent_name: str) -> str:
    return AGENT_COLORS.get(agent_name.lower(), COLORS["white"])

def log_system(message: str):
    print(f"{COLORS['dim']}[{_timestamp()}] [MESH]  {message}{COLORS['reset']}")

def log_register(agent_name: str, role: str):
    color = _agent_color(agent_name)
    print(f"{color}{COLORS['bold']}[{_timestamp()}] [REGISTER] {agent_name.upper()} → {role}{COLORS['reset']}")

def log_message(sender: str, receiver: str, message: str):
    s_color = _agent_color(sender)
    r_color = _agent_color(receiver)
    print(f"\n{COLORS['dim']}[{_timestamp()}]{COLORS['reset']} "
          f"{s_color}{COLORS['bold']}{sender.upper()}{COLORS['reset']} "
          f"{COLORS['dim']}→{COLORS['reset']} "
          f"{r_color}{COLORS['bold']}{receiver.upper()}{COLORS['reset']}")
    print(f"{COLORS['white']}{message.strip()}{COLORS['reset']}")
    print(f"{COLORS['dim']}{'─' * 60}{COLORS['reset']}")

def log_response(agent_name: str, message: str):
    color = _agent_color(agent_name)
    print(f"\n{COLORS['dim']}[{_timestamp()}]{COLORS['reset']} "
          f"{color}{COLORS['bold']}[{agent_name.upper()}] RESPONSE:{COLORS['reset']}")
    print(f"{COLORS['white']}{message.strip()}{COLORS['reset']}")
    print(f"{COLORS['dim']}{'─' * 60}{COLORS['reset']}")

def log_goal(goal: str):
    print(f"\n{COLORS['bold']}{COLORS['cyan']}{'═' * 60}")
    print(f"  MESH GOAL: {goal}")
    print(f"{'═' * 60}{COLORS['reset']}\n")

def log_done():
    print(f"\n{COLORS['bold']}{COLORS['green']}{'═' * 60}")
    print(f"  MESH RUN COMPLETE")
    print(f"{'═' * 60}{COLORS['reset']}\n")

def log_error(message: str):
    print(f"{COLORS['red']}{COLORS['bold']}[{_timestamp()}] [ERROR] {message}{COLORS['reset']}")