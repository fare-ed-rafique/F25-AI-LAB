# Lab 2: Intelligent Agents
# Smart Classroom Agent (Reflex Agent)

class ClassroomAgent:

    def act(self, temp, occupied):

        if not occupied:
            return "ECO"

        if temp > 26:
            return "COOL"

        if temp < 20:
            return "WARM"

        return "IDLE"


# Create agent
agent = ClassroomAgent()

# Test percepts
percepts = [
    (29, True),
    (24, True),
    (29, False)
]

print("Smart Classroom Agent")
print("---------------------")

for percept in percepts:
    action = agent.act(*percept)
    print("Percept:", percept, "Action:", action)
