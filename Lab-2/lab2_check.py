
# Lab 2: Testing and Verification

from lab2_model import ClassroomAgent

agent = ClassroomAgent()

# Test cases
test_cases = [
    (29, True),   # COOL
    (29, True),   # Repeated COOL
    (20, True),   # Boundary: IDLE
    (26, True),   # Boundary: IDLE
    (19, True),   # Transition to WARM
    (29, False)   # Empty classroom: ECO
]

print("LAB 2 - AGENT TESTING")
print("=" * 55)

for step, percept in enumerate(test_cases, 1):

    previous_mode = agent.previous_mode

    target_mode, send_command = agent.act(*percept)

    command_status = "SEND" if send_command else "NO COMMAND"

    print(f"\nTest Case: {step}")
    print(f"Previous Mode: {previous_mode}")
    print(f"Percept: {percept}")
    print(f"Target Mode: {target_mode}")
    print(f"Command Status: {command_status}")

    print("-" * 55)

print("\nAll test cases executed successfully.")
