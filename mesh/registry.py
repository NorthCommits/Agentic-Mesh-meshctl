from mesh.logger import log_register, log_system

class AgentRegistry:
    def __init__(self):
        self._agents = {}

    def register(self, agent):
        self._agents[agent.name] = agent
        log_register(agent.name, agent.role)

    def get(self, name: str):
        agent = self._agents.get(name)
        if not agent:
            raise ValueError(f"Agent '{name}' not found in registry")
        return agent

    def all_agents(self):
        return list(self._agents.values())

    def list_names(self):
        return list(self._agents.keys())

    def summary(self):
        log_system("Registered agents in mesh:")
        for name, agent in self._agents.items():
            log_system(f"  · {name.upper()} — {agent.role}")


# global singleton — imported everywhere
registry = AgentRegistry()