# Sample questions structure for Google Sheets
# This file shows the expected format for your Google Sheets question database

SAMPLE_QUESTIONS = [
    {
        "Question": "Which organelle is known as the powerhouse of the cell?",
        "OptionA": "Nucleus",
        "OptionB": "Mitochondria",
        "OptionC": "Ribosome",
        "OptionD": "Golgi apparatus",
        "CorrectAnswer": "B",
        "Subject": "Biology"
    },
    {
        "Question": "What is the SI unit of force?",
        "OptionA": "Joule",
        "OptionB": "Watt",
        "OptionC": "Newton",
        "OptionD": "Pascal",
        "CorrectAnswer": "C",
        "Subject": "Physics"
    },
    {
        "Question": "What is the chemical formula for water?",
        "OptionA": "H2O",
        "OptionB": "CO2",
        "OptionC": "NaCl",
        "OptionD": "CH4",
        "CorrectAnswer": "A",
        "Subject": "Chemistry"
    },
    {
        "Question": "Who wrote 'Romeo and Juliet'?",
        "OptionA": "Charles Dickens",
        "OptionB": "William Shakespeare",
        "OptionC": "Jane Austen",
        "OptionD": "Mark Twain",
        "CorrectAnswer": "B",
        "Subject": "English"
    },
    {
        "Question": "What is the capital of Bangladesh?",
        "OptionA": "Chittagong",
        "OptionB": "Sylhet",
        "OptionC": "Dhaka",
        "OptionD": "Rajshahi",
        "CorrectAnswer": "C",
        "Subject": "GK"
    }
]

"""
Google Sheets Format:
The first row should contain these headers exactly:
Question | OptionA | OptionB | OptionC | OptionD | CorrectAnswer | Subject

Each subsequent row should contain:
- Question: The question text
- OptionA: Option A text
- OptionB: Option B text  
- OptionC: Option C text
- OptionD: Option D text
- CorrectAnswer: A, B, C, or D
- Subject: Biology, Physics, Chemistry, English, or GK
"""