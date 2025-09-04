# Medical Admission Quiz Bot for Bangladesh

## Project Overview
A production-ready Telegram bot built in Python that provides an interactive quiz system for students preparing for medical admission exams in Bangladesh. The bot supports multiple subjects and question counts, with real-time answer checking and detailed results.

## Recent Changes (September 03, 2025)
- ✅ Created complete Telegram bot with python-telegram-bot library
- ✅ Implemented Google Sheets integration for question database
- ✅ Added interactive menu system with subject selection
- ✅ Built quiz system with A/B/C/D answer buttons
- ✅ Created result calculation and review functionality
- ✅ Set up environment configuration and deployment files
- ✅ Added comprehensive setup instructions

## Project Architecture

### Core Components
1. **main.py** - Main bot application with all handlers and logic
2. **config.py** - Configuration settings and environment variables
3. **sample_questions.py** - Example question format and structure
4. **requirements.txt** - Python dependencies
5. **.env.example** - Environment variables template
6. **setup_instructions.md** - Complete setup and deployment guide

### Bot Features
- **Subject Selection**: Biology, Physics, Chemistry, English, GK, Mixed
- **Question Counts**: 10, 20, 30, 50 questions per quiz
- **Interactive UI**: Inline keyboard buttons for all interactions
- **Real-time Feedback**: Immediate answer validation
- **Results Summary**: Detailed performance analysis
- **Answer Review**: Option to review all questions and correct answers

### Technical Stack
- **Backend**: Python 3.11 with python-telegram-bot
- **Database**: Google Sheets (via gspread)
- **Authentication**: Google Service Account
- **Deployment**: Ready for PythonAnywhere, Railway, Render

### Database Schema (Google Sheets)
```
Question | OptionA | OptionB | OptionC | OptionD | CorrectAnswer | Subject
```

### Environment Variables Required
- `BOT_TOKEN`: Telegram bot token from @BotFather
- `GOOGLE_SHEETS_URL`: Public Google Sheets URL
- `GOOGLE_SERVICE_ACCOUNT_KEY`: JSON service account credentials

## User Workflow
1. User sends `/start` command
2. Bot shows welcome message and "Start Quiz" button
3. User selects subject from inline keyboard
4. User chooses number of questions
5. Bot fetches random questions from Google Sheets
6. User answers each question using A/B/C/D buttons
7. Bot shows immediate feedback for each answer
8. Final results displayed with score percentage
9. Option to review all answers or start new quiz

## Deployment Status
- ✅ Python environment configured
- ✅ Dependencies installed
- ✅ Workflow created and running
- ⏳ Awaiting environment variables setup for full functionality
- ⏳ Awaiting Google Sheets database creation

## Next Steps for User
1. Create Telegram bot with @BotFather
2. Set up Google Sheets question database
3. Configure Google Service Account
4. Set environment variables
5. Deploy to chosen platform (instructions provided)

## User Preferences
- Production-ready code with proper error handling
- Modular, clean architecture
- Support for multiple simultaneous users
- Environment-based configuration
- Comprehensive documentation