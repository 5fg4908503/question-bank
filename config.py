import os

# Bot Configuration
BOT_TOKEN = os.getenv('BOT_TOKEN',
                      '8160406587:AAFxaZj51R-ZfZyap6DCp4T85Op37ZFv_98')
GOOGLE_SHEETS_URL = os.getenv(
    'GOOGLE_SHEETS_URL',
    'https://docs.google.com/spreadsheets/d/1W1Dbn_I221JWZ9Q4zADskBX7cWHpZ-GUDXpR2hj9WL8/edit?gid=0#gid=0'
)

# Google Service Account Key (JSON format)
GOOGLE_SERVICE_ACCOUNT_KEY = os.getenv(
    'c335ef53d162835d9a95b73c94fe064d745d2911', '')

# Quiz Configuration
SUBJECTS = ["Biology", "Physics", "Chemistry", "English", "GK", "Mixed"]
QUESTION_COUNTS = [10, 20, 30, 50]

# Logging Configuration
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
