
# Lab 2: Stateful Smart Classroom Agent

class ClassroomAgent:

    def __init__(self):
        self.previous_mode = None

    def act(self, temp, occupied):

        # Decide target mode
        if not occupied:
            target_mode = "ECO"

        elif temp > 26:
            target_mode = "COOL"

        elif temp < 20:
            target_mode = "WARM"

        else:
            target_mode = "IDLE"

        # Check whether command is required
        if target_mode != self.previous_mode:
            send_command = True
        else:
            send_command = False

        # Update previous mode
        self.previous_mode = target_mode

        return target_mode, send_command


# Create agent
agent = ClassroomAgent()

# Test percepts
percepts = [
    (29, True),
    (29, True),
    (20, True),
    (26, True),
    (19, True),
    (29, False)
]

print("Stateful Smart Classroom Agent")
print("--------------------------------")

for step, percept in enumerate(percepts, 1):

    previous = agent.previous_mode

    target, command = agent.act(*percept)

    print("Step:", step)
    print("Previous Mode:", previous)
    print("Percept:", percept)
    print("Target Mode:", target)
    print("Command:", "SEND" if command else "NO COMMAND")
    print("--------------------------------")
