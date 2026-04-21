"""Question bank, ladder, and safe levels for the KBC Flask game."""

# Full KBC-like prize ladder up to 7 crore.
MONEY_LADDER = [
    1000,
    2000,
    3000,
    5000,
    10000,
    20000,
    40000,
    80000,
    160000,
    320000,
    640000,
    1250000,
    2500000,
    5000000,
    10000000,
    30000000,
    70000000,
]

# Milestone amounts a player cannot fall below once reached.
SAFE_LEVELS = [10000, 320000, 7000000]

# Question structure:
# - question: question text
# - options: list of 4 options
# - answer: exact correct option text
# - difficulty: easy, medium, hard
QUESTIONS = [
    {
        "question": "What is the full form of CPU?",
        "options": [
            "Central Processing Unit",
            "Control Program Unit",
            "Central Program Utility",
            "Computer Power Unit",
        ],
        "answer": "Central Processing Unit",
        "difficulty": "easy",
    },
    {
        "question": "Which language is used to style web pages?",
        "options": ["Python", "HTML", "CSS", "SQL"],
        "answer": "CSS",
        "difficulty": "easy",
    },
    {
        "question": "How many continents are there on Earth?",
        "options": ["5", "6", "7", "8"],
        "answer": "7",
        "difficulty": "easy",
    },
    {
        "question": "Which planet is known as the Red Planet?",
        "options": ["Mars", "Venus", "Jupiter", "Mercury"],
        "answer": "Mars",
        "difficulty": "easy",
    },
    {
        "question": "Who is known as the Father of the Nation in India?",
        "options": ["Jawaharlal Nehru", "Mahatma Gandhi", "Subhas Chandra Bose", "Sardar Patel"],
        "answer": "Mahatma Gandhi",
        "difficulty": "easy",
    },
    {
        "question": "Which HTTP method is commonly used to submit form data securely?",
        "options": ["GET", "POST", "HEAD", "TRACE"],
        "answer": "POST",
        "difficulty": "medium",
    },
    {
        "question": "In Flask, where is user-specific temporary data commonly stored?",
        "options": ["session", "thread", "cache", "template"],
        "answer": "session",
        "difficulty": "medium",
    },
    {
        "question": "Which Indian state has the largest coastline length?",
        "options": ["Tamil Nadu", "Gujarat", "Andhra Pradesh", "Maharashtra"],
        "answer": "Gujarat",
        "difficulty": "medium",
    },
    {
        "question": "What is the value of Pi up to two decimal places?",
        "options": ["3.12", "3.14", "3.16", "3.18"],
        "answer": "3.14",
        "difficulty": "medium",
    },
    {
        "question": "Which data structure works on the principle of FIFO?",
        "options": ["Stack", "Queue", "Tree", "Graph"],
        "answer": "Queue",
        "difficulty": "medium",
    },
    {
        "question": "Which gas is most abundant in the Earth's atmosphere?",
        "options": ["Oxygen", "Carbon Dioxide", "Nitrogen", "Hydrogen"],
        "answer": "Nitrogen",
        "difficulty": "hard",
    },
    {
        "question": "In Python, what will '5 // 2' return?",
        "options": ["2", "2.5", "3", "1"],
        "answer": "2",
        "difficulty": "hard",
    },
    {
        "question": "Who wrote the book 'Discovery of India'?",
        "options": ["Mahatma Gandhi", "Rabindranath Tagore", "Jawaharlal Nehru", "B. R. Ambedkar"],
        "answer": "Jawaharlal Nehru",
        "difficulty": "hard",
    },
    {
        "question": "What is the SI unit of electric resistance?",
        "options": ["Volt", "Ampere", "Ohm", "Watt"],
        "answer": "Ohm",
        "difficulty": "hard",
    },
    {
        "question": "Which Indian classical dance form originated in Kerala?",
        "options": ["Bharatanatyam", "Kathak", "Kathakali", "Odissi"],
        "answer": "Kathakali",
        "difficulty": "hard",
    },
    {
        "question": "Which layer of the OSI model handles routing?",
        "options": ["Transport", "Data Link", "Session", "Network"],
        "answer": "Network",
        "difficulty": "hard",
    },
    {
        "question": "Which is the largest gland in the human body?",
        "options": ["Pancreas", "Liver", "Thyroid", "Pituitary"],
        "answer": "Liver",
        "difficulty": "hard",
    },
]
