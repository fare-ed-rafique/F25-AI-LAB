def scholarship_check(score, documents, attendance, interview):

    if score >= 70 and documents and attendance >= 75 and interview:
        return "Eligible"
    else:
        return "Not Eligible"


test_cases = [
    ("Pass", 80, True, 85, True),
    ("Low Attendance", 80, True, 60, True),
    ("Interview Failed", 80, True, 85, False),
    ("Boundary Score", 70, True, 75, True)
]

print("Scholarship Screening Results")
print("-" * 70)

for name, score, documents, attendance, interview in test_cases:

    result = scholarship_check(score, documents, attendance, interview)

    print("\nTest Case:", name)
    print("Input:", score, documents, attendance, interview)
    print("Expected Result:", "Eligible" if name in ["Pass", "Boundary Score"] else "Not Eligible")
    print("Actual Result:", result)