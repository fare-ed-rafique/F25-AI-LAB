from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

doc = Document()

# Page Settings
section = doc.sections[0]
section.top_margin = Inches(0.7)
section.bottom_margin = Inches(0.7)
section.left_margin = Inches(0.7)
section.right_margin = Inches(0.7)

# Default Font
style = doc.styles['Normal']
style.font.name = 'Arial'
style.font.size = Pt(10)

# Heading Colors
for heading in ['Heading 1', 'Heading 2', 'Heading 3']:
    doc.styles[heading].font.name = 'Arial'
    doc.styles[heading].font.color.rgb = RGBColor(40, 65, 95)

# Table Function
def create_table(headers, rows):

    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = header

        shading = OxmlElement('w:shd')
        shading.set(qn('w:fill'), 'D9EAF7')
        cell._tc.get_or_add_tcPr().append(shading)

        for run in cell.paragraphs[0].runs:
            run.bold = True

    for row in rows:
        cells = table.add_row().cells

        for i, value in enumerate(row):
            cells[i].text = value

    doc.add_paragraph()
    return table


# ==============================
# COVER PAGE
# ==============================

title = doc.add_heading('ARTIFICIAL INTELLIGENCE LAB', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

subtitle = doc.add_paragraph(
    'Lab 2: Intelligent Agents & the PEAS Framework'
)
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

p = doc.add_paragraph('PRACTICAL LAB REPORT')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_paragraph()

create_table(
    ['Student Information', 'Details'],
    [
        ('Name', 'Fareed Rafique'),
        ('Course Code', 'CAI601400'),
        ('Subject', 'Artificial Intelligence Lab'),
        ('Lab Number', '2'),
        ('Topic', 'Intelligent Agents & PEAS Framework')
    ]
)

doc.add_heading('Report Overview', level=1)

doc.add_paragraph(
    'This report covers three main tasks of Lab 2. '
    'It includes PEAS specifications, environment classification '
    'and implementation of a stateful smart classroom agent.'
)

doc.add_page_break()


# ==============================
# INTRODUCTION
# ==============================

doc.add_heading('1. Introduction', level=1)

doc.add_paragraph(
    'An intelligent agent perceives its environment through sensors '
    'or inputs and performs actions through actuators or tools. '
    'A rational agent selects actions that achieve the best expected '
    'performance according to the available information.'
)

doc.add_paragraph(
    'This lab focuses on intelligent agents and their environments. '
    'A smart classroom energy agent is used to demonstrate how '
    'temperature and occupancy information can be used to select '
    'different operating modes.'
)


# ==============================
# TASK 1: PEAS
# ==============================

doc.add_heading('2. Task 1: PEAS Specifications', level=1)

doc.add_paragraph(
    'PEAS stands for Performance, Environment, Actuators and Sensors. '
    'It describes the important components of an intelligent agent.'
)

# Delivery Robot

doc.add_heading('2.1 Delivery Robot', level=2)

doc.add_paragraph(
    'A delivery robot is an intelligent agent that delivers packages '
    'from one location to another while avoiding obstacles and ensuring safety.'
)

create_table(
    ['PEAS Component', 'Description'],
    [
        ('Performance',
         'Fast delivery, package safety, collision avoidance and low energy consumption.'),

        ('Environment',
         'University campus, classrooms, corridors, students, staff and obstacles.'),

        ('Actuators',
         'Wheels, robotic arms, display screen and speaker.'),

        ('Sensors',
         'Camera, GPS, ultrasonic sensors and proximity sensors.')
    ]
)

doc.add_heading('Performance Trade-off', level=3)

doc.add_paragraph(
    'The robot must balance delivery speed and safety. '
    'It should not move too fast when students or obstacles are nearby.'
)

doc.add_heading('Operational Assumptions', level=3)

for item in [
    'The robot operates inside a university campus.',
    'It has access to cameras, GPS and obstacle sensors.',
    'It moves between predefined campus locations.',
    'It operates within its assigned delivery area.'
]:
    doc.add_paragraph(item, style='List Bullet')


# Student Support Agent

doc.add_heading('2.2 LLM-Based Student Support Agent', level=2)

doc.add_paragraph(
    'An LLM-based student support agent helps students by answering '
    'academic questions, explaining concepts and providing university information.'
)

create_table(
    ['PEAS Component', 'Description'],
    [
        ('Performance',
         'Accurate answers, fast responses, student satisfaction and reliability.'),

        ('Environment',
         'University website, student portal, course materials and student queries.'),

        ('Actuators',
         'Text responses, explanations, summaries and notifications.'),

        ('Sensors',
         'Student questions, uploaded documents, course materials and university information.')
    ]
)

doc.add_heading('Performance Trade-off', level=3)

doc.add_paragraph(
    'The agent must balance response speed and answer accuracy. '
    'It should not provide unsupported information just to answer quickly.'
)

doc.add_heading('Operational Assumptions', level=3)

for item in [
    'The agent can access approved university course materials and FAQs.',
    'Students can submit questions and upload documents.',
    'The agent uses an LLM to generate responses.',
    'It cannot access private student records without authorization.',
    'If information is unavailable, it should communicate its limitations.'
]:
    doc.add_paragraph(item, style='List Bullet')


# ==============================
# TASK 2: ENVIRONMENT
# ==============================

doc.add_heading('3. Task 2: Environment Classification', level=1)

doc.add_paragraph(
    'Intelligent agent environments can be classified according '
    'to observability and uncertainty.'
)

doc.add_heading('3.1 Delivery Robot', level=2)

create_table(
    ['Dimension', 'Classification', 'Explanation'],
    [
        ('Observability',
         'Partially Observable',
         'The robot cannot observe every detail. Some obstacles may remain hidden.'),

        ('Uncertainty',
         'Stochastic',
         'Students may move unexpectedly and obstacles can change the robot path.')
    ]
)

doc.add_paragraph(
    'In a simplified simulator with a complete map and fixed movement '
    'rules, the environment can be fully observable and deterministic.'
)

doc.add_heading('3.2 LLM-Based Student Support Agent', level=2)

create_table(
    ['Dimension', 'Classification', 'Explanation'],
    [
        ('Observability',
         'Partially Observable',
         'The agent cannot know the complete knowledge and intentions of every student.'),

        ('Uncertainty',
         'Stochastic',
         'An LLM may generate different responses to similar questions, '
         'and retrieved information may be incomplete.')
    ]
)

doc.add_paragraph(
    'In a simplified simulator with fixed questions, predefined answers '
    'and fixed rules, the environment can be deterministic. '
    'If its complete state is available, it can also be fully observable.'
)

doc.add_heading('3.3 Classification Summary', level=2)

create_table(
    ['Agent', 'Observability', 'Environment'],
    [
        ('Delivery Robot',
         'Partially Observable',
         'Stochastic'),

        ('LLM Student Support Agent',
         'Partially Observable',
         'Stochastic')
    ]
)


# ==============================
# TASK 3: STATEFUL AGENT
# ==============================

doc.add_heading('4. Task 3: Stateful Smart Classroom Agent', level=1)

doc.add_paragraph(
    'The smart classroom agent observes temperature and occupancy. '
    'It selects an operating mode based on predefined conditions.'
)

doc.add_heading('4.1 Decision Rules', level=2)

create_table(
    ['Condition', 'Target Mode'],
    [
        ('Room is not occupied', 'ECO'),
        ('Occupied and temperature > 26°C', 'COOL'),
        ('Occupied and temperature < 20°C', 'WARM'),
        ('Occupied and temperature between 20°C and 26°C', 'IDLE')
    ]
)

doc.add_paragraph(
    'Occupancy has priority over temperature. An empty room always '
    'selects ECO mode. At exactly 20°C and 26°C, an occupied room '
    'selects IDLE mode.'
)

doc.add_heading('4.2 Stateful Agent Implementation', level=2)

doc.add_paragraph(
    'The stateful agent stores the previous target mode in an internal '
    'variable. It compares the new target mode with the previous mode. '
    'If both modes are the same, it does not send another command. '
    'If the mode changes, it sends a new command.'
)

doc.add_heading('4.3 Reflex Agent vs Stateful Agent', level=2)

create_table(
    ['Feature', 'Reflex Agent', 'Stateful Agent'],
    [
        ('Memory',
         'Does not remember previous mode.',
         'Stores previous target mode.'),

        ('Repeated Commands',
         'May repeat identical commands.',
         'Avoids repeated commands.'),

        ('Output',
         'Returns selected mode.',
         'Returns mode and command status.'),

        ('Decision',
         'Uses current percept.',
         'Uses current percept and previous state.')
    ]
)


# ==============================
# TESTING RESULTS
# ==============================

doc.add_heading('5. Testing and Verification', level=1)

doc.add_paragraph(
    'The stateful agent was tested using six percepts to verify '
    'repeated commands, temperature boundaries, mode transitions '
    'and the empty-room condition.'
)

create_table(
    ['Step', 'Previous Mode', 'Percept', 'Target Mode', 'Command'],
    [
        ('1', 'None', '(29, True)', 'COOL', 'SEND'),
        ('2', 'COOL', '(29, True)', 'COOL', 'NO COMMAND'),
        ('3', 'COOL', '(20, True)', 'IDLE', 'SEND'),
        ('4', 'IDLE', '(26, True)', 'IDLE', 'NO COMMAND'),
        ('5', 'IDLE', '(19, True)', 'WARM', 'SEND'),
        ('6', 'WARM', '(29, False)', 'ECO', 'SEND')
    ]
)


# ==============================
# EDGE CASE ANALYSIS
# ==============================

doc.add_heading('6. Edge Case Analysis', level=1)

doc.add_heading('Repeated Percepts', level=2)

doc.add_paragraph(
    'The first two test cases use the same percept (29, True). '
    'The agent selects COOL both times. However, it sends the command '
    'only during the first step. During the second step, it returns '
    'NO COMMAND because the previous mode is already COOL.'
)

doc.add_heading('Temperature Boundaries', level=2)

doc.add_paragraph(
    'At exactly 20°C and 26°C, the agent selects IDLE because '
    'the conditions use strict less-than and greater-than operators.'
)

doc.add_heading('Empty Classroom', level=2)

doc.add_paragraph(
    'When the room is empty, the agent selects ECO even if the '
    'temperature is above 26°C. This confirms occupancy priority.'
)


# ==============================
# RESULTS
# ==============================

doc.add_heading('7. Results and Interpretation', level=1)

doc.add_paragraph(
    'The basic reflex agent produced the expected modes for the '
    'provided inputs: COOL, IDLE and ECO.'
)

doc.add_paragraph(
    'The stateful agent successfully remembered its previous mode '
    'and avoided sending identical commands repeatedly. '
    'All six test cases produced the expected target modes and '
    'command statuses.'
)


# ==============================
# LIMITATIONS
# ==============================

doc.add_heading('8. Limitations and Improvements', level=1)

for item in [
    'The agent uses only temperature and occupancy information.',
    'The temperature thresholds are fixed.',
    'The program assumes valid sensor inputs.',
    'Remembering the previous mode does not implement hysteresis.',
    'The program does not control real classroom hardware.'
]:
    doc.add_paragraph(item, style='List Bullet')

doc.add_paragraph(
    'Future improvements can include sensor validation, input error '
    'handling, logging and hysteresis to reduce frequent switching '
    'when temperature readings fluctuate near a threshold.'
)


# ==============================
# REFLECTION
# ==============================

doc.add_heading('9. Reflection', level=1)

reflection = [
    ('What did you learn?',
     'I learned how intelligent agents receive percepts and select actions. '
     'I also learned how PEAS describes an agent environment.'),

    ('How will you apply this?',
     'This approach can be used in automation systems where commands '
     'should only be sent when the desired operating state changes.'),

    ('What failed or surprised you?',
     'The repeated percept test showed that a reflex agent may repeat '
     'the same command. The stateful agent solves this issue.'),

    ('What would you do differently?',
     'I would add input validation, more test cases and better error handling.')
]

for question, answer in reflection:
    p = doc.add_paragraph()
    r = p.add_run(question + ' ')
    r.bold = True
    p.add_run(answer)


# ==============================
# RESPONSIBLE PRACTICE
# ==============================

doc.add_heading('10. Responsible Practice', level=1)

doc.add_paragraph(
    'Performance measures should include safety and constraints, '
    'not only speed or task completion. A delivery robot should avoid '
    'unsafe movement. A student-support agent should avoid unsupported '
    'answers and protect private information. The classroom program '
    'uses simulated operating modes and does not control real equipment.'
)


# ==============================
# CONCLUSION
# ==============================

doc.add_heading('11. Conclusion', level=1)

doc.add_paragraph(
    'This lab covered PEAS specifications, environment classification '
    'and the implementation of a stateful smart classroom agent. '
    'Testing confirmed the temperature boundaries, occupancy priority, '
    'mode transitions and prevention of repeated commands. '
    'The practical work demonstrates important concepts of intelligent '
    'agents and responsible AI system design.'
)


# ==============================
# SAVE REPORT
# ==============================

doc.save('Lab2_Report.docx')

print('Lab 2 Report created successfully!')
print('File: Lab2_Report.docx')