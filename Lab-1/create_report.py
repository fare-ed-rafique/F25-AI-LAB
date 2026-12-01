from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

doc = Document()

# Page margins
section = doc.sections[0]
section.top_margin = Inches(0.7)
section.bottom_margin = Inches(0.7)

# Default font
style = doc.styles['Normal']
style.font.name = 'Arial'
style.font.size = Pt(11)


def heading(text, level=1):
    doc.add_heading(text, level=level)


def paragraph(text):
    doc.add_paragraph(text)


def add_table(headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for i, header in enumerate(headers):
        table.rows[0].cells[i].text = header

    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)


# COVER PAGE
title = doc.add_heading('ARTIFICIAL INTELLIGENCE LAB', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

p = doc.add_paragraph('LAB REPORT - 01')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_paragraph('\n')

details = [
    ('Student Name', 'Fareed Rafique'),
    ('Roll Number', 'SU92-BSSEM-F24-070'),
    ('Course Code', 'CAI601400'),
    ('Subject', 'Artificial Intelligence Lab'),
    ('Lab Topic', 'Introduction to AI & Paradigms'),
    ('Submitted To', 'Course Instructor'),
    ('Semester', 'Fall 2026')
]

add_table(['Information', 'Details'], details)

doc.add_page_break()


# INTRODUCTION
heading('1. Introduction')

paragraph(
    'Artificial Intelligence (AI) is a field of computer science '
    'that develops systems capable of performing tasks related to '
    'learning, reasoning, problem-solving and decision-making.'
)

paragraph(
    'The purpose of this lab is to understand AI history, '
    'symbolic AI, probability-based AI and the limitations '
    'of conversational intelligence.'
)


# TASK 1
heading('2. Task 1 - AI History Timeline')

paragraph(
    'The following timeline presents five important milestones '
    'in the development of Artificial Intelligence.'
)

timeline = [
    ('1950', 'Turing Test',
     'Alan Turing proposed a conversational test to examine '
     'whether machine responses could appear human-like.',
     'OECD (2019)'),

    ('1956', 'Dartmouth Conference',
     'The Dartmouth workshop helped establish Artificial '
     'Intelligence as a research field.',
     'Stanford AI100'),

    ('1974-1980', 'First AI Winter',
     'AI research experienced reduced funding and interest '
     'because early expectations were not achieved.',
     'MIT Lincoln Laboratory'),

    ('2012', 'AlexNet',
     'AlexNet demonstrated a major improvement in image '
     'recognition using deep learning.',
     'Krizhevsky et al. (2012)'),

    ('2017', 'Transformer Architecture',
     'The Transformer architecture introduced a new approach '
     'to processing sequences and became important in modern AI.',
     'Vaswani et al. (2017)')
]

add_table(
    ['Year', 'Milestone', 'Significance', 'Source'],
    timeline
)


# TASK 2
heading('3. Task 2 - Rule-Based Decision System')

paragraph(
    'In this task, a scholarship screening system is developed '
    'using four transparent conditions.'
)

paragraph('The system checks the following conditions:')

conditions = [
    'Academic score must be at least 70.',
    'All required documents must be complete.',
    'Attendance must be at least 75%.',
    'The applicant must pass the interview.'
]

for item in conditions:
    doc.add_paragraph(item, style='List Bullet')

paragraph(
    'All thresholds are synthetic assumptions for this laboratory '
    'exercise and do not represent an actual scholarship policy.'
)

heading('Python Implementation', 2)

code = '''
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

for name, score, documents, attendance, interview in test_cases:
    result = scholarship_check(
        score, documents, attendance, interview
    )
    print(name, result)
'''

p = doc.add_paragraph()
run = p.add_run(code)
run.font.name = 'Consolas'
run.font.size = Pt(9)

heading('Test Cases and Results', 2)

test_results = [
    ('Pass', '80, True, 85, True', 'Eligible', 'Eligible'),
    ('Low Attendance', '80, True, 60, True',
     'Not Eligible', 'Not Eligible'),
    ('Interview Failed', '80, True, 85, False',
     'Not Eligible', 'Not Eligible'),
    ('Boundary Score', '70, True, 75, True',
     'Eligible', 'Eligible')
]

add_table(
    ['Test Case', 'Input', 'Expected', 'Actual'],
    test_results
)

paragraph(
    'The four test cases were selected to verify one successful '
    'application, failure of each additional condition, and the '
    'minimum academic score boundary.'
)


# COMPARISON
heading('4. Symbolic vs Probability-Based AI')

comparison = [
    ('Knowledge', 'Explicit rules', 'Patterns learned from data'),
    ('Strength', 'Transparent decisions', 'Can identify complex patterns'),
    ('Limitation', 'Requires manual rule updates',
     'Depends on data quality'),
    ('Example', 'Expert system', 'Spam classifier')
]

add_table(
    ['Aspect', 'Symbolic AI', 'Probability-Based AI'],
    comparison
)

heading('Disagreement Analysis', 2)

disagreements = [
    ('complete_high', 'Review', 'Review', 'False'),
    ('complete_low', 'Hold', 'Review', 'True'),
    ('incomplete_high', 'Hold', 'Review', 'True'),
    ('boundary', 'Review', 'Review', 'False')
]

add_table(
    ['Case', 'Symbolic', 'Threshold', 'Disagreement'],
    disagreements
)

paragraph(
    'The results show that explicit rules and probability thresholds '
    'can produce different decisions. The incomplete_high case '
    'shows that a high probability value does not automatically '
    'satisfy document completeness.'
)

paragraph(
    'These results compare system behavior only. They do not '
    'measure prediction accuracy because no ground-truth dataset '
    'is provided.'
)


# TASK 3
heading('5. Task 3 - Turing Test vs General Intelligence')

paragraph(
    'The Turing Test was proposed by Alan Turing in 1950. '
    'It evaluates whether a machine can communicate in a way '
    'that is difficult to distinguish from a human.'
)

paragraph(
    'Passing the Turing Test does not prove general intelligence. '
    'A machine may produce fluent answers without correctly '
    'understanding information or completing practical tasks.'
)

heading('Scholarship Example', 2)

paragraph(
    'An AI assistant may confidently tell an applicant that '
    'their scholarship application is complete because their '
    'academic score is high. However, it may overlook a missing '
    'document. This demonstrates that fluent communication '
    'does not always mean correct reasoning.'
)

heading('Additional Reliability Test', 2)

paragraph(
    'The system can be tested with different scholarship '
    'applications containing complete documents, missing '
    'documents, low scores and boundary values. Its decisions '
    'can then be compared with predefined rules.'
)


# FAILURE ANALYSIS
heading('6. Failure Analysis')

paragraph(
    'One important failure occurs when an application has a high '
    'score but incomplete documents. A probability-based system '
    'may flag it for review, while the symbolic system places '
    'it on hold.'
)

paragraph(
    'The likely cause is that the probability threshold does not '
    'include document completeness. An improvement would be to '
    'include document validation and human review before making '
    'a final decision.'
)


# REFLECTION
heading('7. Reflection')

reflection = [
    'I learned the difference between symbolic and probability-based AI.',
    'I understood how explicit conditions affect system decisions.',
    'I learned that passing a conversational test does not prove general intelligence.',
    'I understood the importance of testing boundary cases and system limitations.'
]

for item in reflection:
    doc.add_paragraph(item, style='List Bullet')


# CONCLUSION
heading('8. Conclusion')

paragraph(
    'In this lab, I explored important AI historical milestones '
    'and implemented rule-based and probability-based decision '
    'systems. The experiments demonstrated how different '
    'approaches can produce different results. I also learned '
    'that reliable task performance requires testing, validation '
    'and careful evaluation.'
)


# REFERENCES
heading('9. References')

references = [
    'OECD (2019). Artificial Intelligence in Society. '
    'https://www.oecd.org/en/publications/artificial-intelligence-in-society_eedfee77-en.html',

    'Stanford AI100. Appendix I: A Short History of AI. '
    'https://ai100.stanford.edu/reports/2016-report/appendix-i-short-history-ai',

    'MIT Lincoln Laboratory. A Short History of Artificial Intelligence. '
    'https://www.ll.mit.edu/',

    'Krizhevsky, A., Sutskever, I., and Hinton, G. (2012). '
    'ImageNet Classification with Deep Convolutional Neural Networks.',

    'Vaswani, A. et al. (2017). Attention Is All You Need.'
]

for ref in references:
    doc.add_paragraph(ref, style='List Number')


# SAVE DOCUMENT
doc.save('Lab1_Report.docx')

print('Lab 1 Report created successfully!')