# meshctl — Agentic Mesh in Your Terminal

<p align="center">
  <img src="https://img.shields.io/badge/python-3.10+-blue?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/OpenAI-GPT--4o-412991?style=for-the-badge&logo=openai&logoColor=white"/>
  <img src="https://img.shields.io/badge/Tavily-Search-orange?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/license-MIT-green?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/architecture-agentic--mesh-blueviolet?style=for-the-badge"/>
</p>

> A non-linear multi-agent system where specialized AI agents collaborate, debate, and refine outputs through dynamic back-and-forth communication — powered by a single command.

---

## What Is This?

Most multi-agent systems are linear pipelines: Agent A → Agent B → Agent C → done.

**meshctl** is different.

Agents in this mesh communicate dynamically. A Critic can send a draft back to the Writer. The Writer can request more research. The Researcher can loop back with additional findings. The mesh runs until the output is genuinely good — not just complete.

This project is a hands-on implementation of **Agentic Mesh** architecture, one of the most important emerging patterns in enterprise AI for 2025-26. It covers:

- Agent registries and capability-based self-registration
- Non-linear mesh routing with dynamic hop resolution
- Real-time web research via Tavily injected at the agent level
- Full audit trail of every inter-agent message in the terminal
- Governance via max-hop limits and signal-based flow control

---

## Demo

```
$ python3 main.py "Write a competitive analysis of Gilead's HIV drugs"

════════════════════════════════════════════════════════════
  MESH GOAL: Write a competitive analysis of Gilead's HIV drugs
════════════════════════════════════════════════════════════

[10:21:03] [REGISTER] ORCHESTRATOR → Mesh Orchestrator
[10:21:03] [REGISTER] RESEARCHER   → Deep Research Specialist
[10:21:03] [REGISTER] WRITER       → Professional Content Writer
[10:21:03] [REGISTER] CRITIC       → Critical Reviewer and Quality Controller

[10:21:03] [MESH] Hop 1: ORCHESTRATOR → RESEARCHER
[10:21:03] Researcher searching web for: 'Gilead HIV drugs competitive analysis'

[10:21:05] ORCHESTRATOR → RESEARCHER
Provide detailed research findings on Gilead's HIV drug portfolio...
────────────────────────────────────────────────────────────

[10:21:09] [RESEARCHER] RESPONSE:
• Gilead's HIV portfolio is led by Biktarvy (bictegravir/FTC/TAF)...
• Key competitors include ViiV Healthcare (Cabenuva) and Merck (Isentress)...
────────────────────────────────────────────────────────────

[10:21:09] [MESH] Hop 2: RESEARCHER → WRITER
...

[10:21:19] [MESH] Hop 4: CRITIC → WRITER  ← (revision requested)
...

[10:21:28] [MESH] Hop 6: CRITIC → ORCHESTRATOR  ← (approved)
...

════════════════════════════════════════════════════════════
  MESH RUN COMPLETE
════════════════════════════════════════════════════════════
```

---

## Architecture

```
meshctl/
├── main.py                  # single entry point
├── mesh/
│   ├── agent.py             # base Agent class (OpenAI + conversation memory)
│   ├── registry.py          # AgentRegistry singleton
│   ├── router.py            # MeshRouter (routes messages between agents)
│   ├── run_engine.py        # RunEngine (non-linear hop loop + signal parser)
│   └── logger.py            # color-coded terminal logging
├── agents/
│   ├── orchestrator.py      # kicks off the goal, receives final output
│   ├── researcher.py        # Tavily-powered web search + research synthesis
│   ├── writer.py            # drafts polished content from research
│   └── critic.py            # reviews, requests revisions, approves final output
├── .env                     # API keys (not committed)
└── requirements.txt
```

---

## How the Mesh Works

Every agent self-registers into a global `AgentRegistry` on import. The `RunEngine` starts with a goal and routes it through the mesh dynamically based on signals each agent emits at the end of their response.

```
orchestrator → researcher  (goal briefing)
researcher   → writer      (research findings + web search results)
writer       → critic      (first draft)
critic       → writer      (NEEDS REVISION — sends back with feedback)
writer       → critic      (revised draft)
critic       → researcher  (missing facts — requests more research)
researcher   → writer      (additional findings)
writer       → critic      (updated draft)
critic       → orchestrator (APPROVED — final output)
```

Each agent ends their response with a routing signal:

```
NEXT: writer        ← route to writer
NEXT: researcher    ← route back to researcher
NEXT: critic        ← route to critic
NEXT: orchestrator  ← mesh run complete
```

The `RunEngine` parses this signal, strips it from the visible output, and routes the next hop automatically. A `MAX_HOPS` safety limit prevents infinite loops.

---

## Agents

| Agent | Role | Routing Behavior |
|---|---|---|
| **Orchestrator** | Kicks off the goal, presents final output | Entry + exit point only |
| **Researcher** | Live web search via Tavily + research synthesis | Routes to Writer always |
| **Writer** | Crafts polished drafts from findings | Routes to Critic or back to Researcher |
| **Critic** | Reviews quality, requests revisions or approves | Routes to Writer, Researcher, or Orchestrator |

---

## Quickstart

**1. Clone the repo**

```bash
git clone https://github.com/NorthCommits/meshctl.git
cd meshctl
```

**2. Create a virtual environment**

```bash
python3 -m venv venv
source venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure your `.env`**

```env
OPENAI_API_KEY=your_openai_key_here
OPENAI_MODEL=gpt-4o
TAVILY_API_KEY=your_tavily_key_here
```

**5. Run the mesh**

```bash
python3 main.py "Your goal here"
```

---

## Example Goals

```bash
python3 main.py "Write a competitive analysis of Gilead's HIV drugs"
python3 main.py "Summarize the latest developments in large language models"
python3 main.py "Explain the business case for adopting agentic AI in pharma"
python3 main.py "What are the risks and opportunities of the UAE AI strategy 2031"
```

---

## Key Concepts Demonstrated

| Concept | Where |
|---|---|
| Agent Registry | `mesh/registry.py` |
| Mesh Routing | `mesh/router.py` |
| Non-linear Hop Loop | `mesh/run_engine.py` |
| Signal-based Flow Control | `parse_next()` in `run_engine.py` |
| Real-time RAG at Agent Level | `agents/researcher.py` |
| Conversation Memory per Agent | `mesh/agent.py` |
| Governance (max hops) | `MAX_HOPS` in `run_engine.py` |

---

## Requirements

```
openai
python-dotenv
tavily-python
```

Python 3.10 or higher recommended.

---

## Roadmap

- [ ] Persistent trace logs saved to file after each run
- [ ] `meshctl status` command to inspect agent registry
- [ ] Support for additional agents (fact-checker, summarizer)
- [ ] Configurable mesh topology via YAML
- [ ] LangSmith / OpenTelemetry observability integration
- [ ] Support for local models via Ollama

---

## Author

Built by [Swapnil Bhattacharya](https://github.com/NorthCommits) — AI/GenAI Engineer specializing in multi-agent systems, RAG architectures, and agentic AI pipelines.

---

## License

MIT License — free to use, modify, and build on.