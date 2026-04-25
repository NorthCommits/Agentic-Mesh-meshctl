import sys
import os

# make sure project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.orchestrator import orchestrator
from agents.researcher import researcher
from agents.writer import writer
from agents.critic import critic
from mesh.run_engine import engine


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py \"your goal here\"")
        sys.exit(1)

    goal = " ".join(sys.argv[1:])
    engine.run(goal)


if __name__ == "__main__":
    main()