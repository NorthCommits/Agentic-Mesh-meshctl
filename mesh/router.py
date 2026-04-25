from mesh.registry import registry
from mesh.logger import log_system, log_error


class MeshRouter:
    def route(self, sender: str, receiver: str, message: str) -> str:
        log_system(f"Routing: {sender.upper()} → {receiver.upper()}")

        try:
            agent = registry.get(receiver)
            response = agent.receive(sender, message)
            return response

        except ValueError as e:
            log_error(str(e))
            return f"[ROUTER ERROR] {str(e)}"

    def broadcast(self, sender: str, message: str) -> dict:
        log_system(f"Broadcasting from {sender.upper()} to all agents")

        results = {}
        for agent in registry.all_agents():
            if agent.name != sender:
                results[agent.name] = self.route(sender, agent.name, message)

        return results


# global singleton
router = MeshRouter()