from mesh.registry import registry
from mesh.logger import log_system, log_goal, log_done, log_error

MAX_HOPS = 20  # safety limit


class RunEngine:
    def run(self, goal: str):
        log_goal(goal)

        # mesh always starts with orchestrator sending to researcher
        current_sender = "orchestrator"
        current_receiver = "researcher"
        current_message = goal

        hops = 0

        while hops < MAX_HOPS:
            hops += 1
            log_system(f"Hop {hops}: {current_sender.upper()} → {current_receiver.upper()}")

            try:
                agent = registry.get(current_receiver)
            except ValueError as e:
                log_error(str(e))
                break

            action_type, target, message = agent.receive(
                sender=current_sender,
                message=current_message
            )

            if action_type == "finish":
                log_system(f"{current_receiver.upper()} finished. Mesh run complete.")
                log_done()
                return

            elif action_type == "route":
                if not target or target not in registry.list_names():
                    log_error(f"{current_receiver.upper()} tried to route to unknown agent '{target}'. Stopping.")
                    break

                # next hop
                current_sender = current_receiver
                current_receiver = target
                current_message = message

            else:
                log_error(f"Unknown action type '{action_type}' from {current_receiver.upper()}. Stopping.")
                break

        log_error(f"Mesh stopped after {hops} hops.")
        log_done()


# global singleton
engine = RunEngine()