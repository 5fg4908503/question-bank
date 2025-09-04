import os
import random
import logging
from typing import Dict, List, Any, Optional
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import gspread
from google.oauth2.service_account import Credentials

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO)
logger = logging.getLogger(__name__)

# Bot configuration
BOT_TOKEN = os.getenv('BOT_TOKEN',
                      '8160406587:AAFxaZj51R-ZfZyap6DCp4T85Op37ZFv_98')
GOOGLE_SHEETS_URL = 'https://docs.google.com/spreadsheets/d/1W1Dbn_I221JWZ9Q4zADskBX7cWHpZ-GUDXpR2hj9WL8/edit?gid=0#gid=0'

# No sample questions - bot will use Google Sheets database only


# Google Sheets setup
def get_google_sheets_client() -> Optional[gspread.Client]:
    """Initialize Google Sheets client"""
    try:
        # Use service account credentials from environment
        import json
        creds_json = os.getenv('c335ef53d162835d9a95b73c94fe064d745d2911')
        if creds_json:
            creds_dict = json.loads(creds_json)
            creds = Credentials.from_service_account_info(
                creds_dict,
                scopes=[
                    'https://www.googleapis.com/auth/spreadsheets.readonly'
                ])
        else:
            # Fallback to service account file
            creds = Credentials.from_service_account_file(
                'service_account.json',
                scopes=[
                    'https://www.googleapis.com/auth/spreadsheets.readonly'
                ])

        client = gspread.authorize(creds)
        return client
    except Exception as e:
        logger.error(f"Failed to initialize Google Sheets client: {e}")
        return None


# Quiz data and state management
class QuizManager:

    def __init__(self):
        self.client = get_google_sheets_client()
        self.subjects = [
            "Biology", "Physics", "Chemistry", "English", "GK", "Mixed"
        ]
        self.question_counts = [10, 20, 30, 50]

    def get_questions(self, subject: str, count: int) -> List[Dict[str, Any]]:
        """Fetch questions from Google Sheets or use sample data"""
        try:
            # First try Google Sheets if configured
            if GOOGLE_SHEETS_URL and GOOGLE_SHEETS_URL.strip():
                try:
                    # For public sheets, we can try to read without authentication
                    import requests
                    import csv
                    from io import StringIO

                    # Extract sheet ID from URL and create CSV export URL
                    if "spreadsheets/d/" in GOOGLE_SHEETS_URL:
                        sheet_id = GOOGLE_SHEETS_URL.split(
                            "/spreadsheets/d/")[1].split("/")[0]
                        csv_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid=0"
                    else:
                        csv_url = GOOGLE_SHEETS_URL + "/export?format=csv"

                    logger.info(
                        f"Trying to fetch from Google Sheets: {csv_url}")
                    response = requests.get(csv_url, timeout=10)
                    # Fix encoding for Bengali/Unicode text
                    response.encoding = 'utf-8'
                    logger.info(
                        f"Google Sheets response status: {response.status_code}"
                    )

                    if response.status_code == 200 and not response.text.startswith(
                            '<HTML>'):
                        # Parse CSV data
                        csv_data = StringIO(response.text)
                        reader = csv.DictReader(csv_data)
                        records = list(reader)

                        logger.info(
                            f"Found {len(records)} records in Google Sheets")
                        if records:
                            # Filter by subject (if not Mixed)
                            if subject != "Mixed":
                                filtered_records = [
                                    r for r in records
                                    if str(r.get('Subject', '')).strip() ==
                                    subject
                                ]
                            else:
                                filtered_records = records

                            logger.info(
                                f"Filtered to {len(filtered_records)} records for subject: {subject}"
                            )
                            # Randomly select questions
                            if len(filtered_records) >= count:
                                selected_questions = random.sample(
                                    filtered_records, count)
                                logger.info(
                                    f"✅ SUCCESS: Fetched {len(selected_questions)} questions from Google Sheets"
                                )
                                return selected_questions
                            elif filtered_records:
                                logger.info(
                                    f"✅ SUCCESS: Using all {len(filtered_records)} available questions from Google Sheets"
                                )
                                return filtered_records
                    else:
                        logger.warning(
                            f"Sheet is private or inaccessible. Response: {response.text[:200]}"
                        )
                except Exception as e:
                    logger.warning(f"Could not fetch from Google Sheets: {e}")

            # No sample questions - return error message
            logger.error("❌ Google Sheets is not accessible and no sample questions available")
            return [{"Question": "Error: Could not load questions from Google Sheets. Please make sure the sheet is public and contains questions.", "OptionA": "Try again", "OptionB": "Check setup", "OptionC": "Contact admin", "OptionD": "Restart bot", "CorrectAnswer": "A", "Subject": "Error"}]

        except Exception as e:
            logger.error(f"Error fetching questions: {e}")
            # No sample questions - return error message
            logger.error("❌ Error occurred and no sample questions available")
            return [{"Question": "Error: Failed to load questions. Please try again later.", "OptionA": "Retry", "OptionB": "Check connection", "OptionC": "Contact support", "OptionD": "Restart", "CorrectAnswer": "A", "Subject": "Error"}]

    def format_question(self, question_data: Dict[str, Any],
                        question_num: int) -> str:
        """Format question text"""
        question_text = f"❓ *Question {question_num}:*\n\n"
        question_text += f"{question_data.get('Question', '')}\n\n"
        question_text += f"🅰️ A) {question_data.get('OptionA', '')}\n"
        question_text += f"🅱️ B) {question_data.get('OptionB', '')}\n"
        question_text += f"🅲️ C) {question_data.get('OptionC', '')}\n"
        question_text += f"🅳️ D) {question_data.get('OptionD', '')}"

        return question_text


quiz_manager = QuizManager()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start command"""
    if not update.effective_user or not update.message:
        return

    user = update.effective_user
    welcome_text = f"🎓 Welcome to Medical Admission Quiz Bot, {user.first_name}!\n\n"
    welcome_text += "📚 This bot helps you prepare for medical admission exams in Bangladesh.\n\n"
    welcome_text += "Choose your preferred subject and number of questions to start practicing!"

    keyboard = [[
        InlineKeyboardButton("📖 Start Quiz", callback_data="start_quiz")
    ]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(welcome_text,
                                    reply_markup=reply_markup,
                                    parse_mode='Markdown')


async def show_subject_menu(update: Update,
                            context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show subject selection menu"""
    keyboard = []

    # Subject buttons (2 per row)
    subjects = quiz_manager.subjects
    for i in range(0, len(subjects), 2):
        row = []
        for j in range(i, min(i + 2, len(subjects))):
            subject = subjects[j]
            emoji = {
                "Biology": "🧬",
                "Physics": "⚛️",
                "Chemistry": "🧪",
                "English": "📝",
                "GK": "🧠",
                "Mixed": "🎯"
            }
            row.append(
                InlineKeyboardButton(f"{emoji.get(subject, '📚')} {subject}",
                                     callback_data=f"subject_{subject}"))
        keyboard.append(row)

    reply_markup = InlineKeyboardMarkup(keyboard)
    text = "📚 *Choose your subject:*"

    if update.callback_query:
        await update.callback_query.edit_message_text(
            text, reply_markup=reply_markup, parse_mode='Markdown')
    elif update.message:
        await update.message.reply_text(text,
                                        reply_markup=reply_markup,
                                        parse_mode='Markdown')


async def show_count_menu(update: Update, context: ContextTypes.DEFAULT_TYPE,
                          subject: str) -> None:
    """Show question count selection menu"""
    if not update.callback_query:
        return

    keyboard = []

    # Question count buttons (2 per row)
    counts = quiz_manager.question_counts
    for i in range(0, len(counts), 2):
        row = []
        for j in range(i, min(i + 2, len(counts))):
            count = counts[j]
            row.append(
                InlineKeyboardButton(f"📝 {count} Questions",
                                     callback_data=f"count_{subject}_{count}"))
        keyboard.append(row)

    # Back button
    keyboard.append([
        InlineKeyboardButton("🔙 Back to Subjects", callback_data="start_quiz")
    ])

    reply_markup = InlineKeyboardMarkup(keyboard)
    text = f"🔢 *How many questions do you want for {subject}?*"

    await update.callback_query.edit_message_text(text,
                                                  reply_markup=reply_markup,
                                                  parse_mode='Markdown')


async def start_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE,
                     subject: str, count: int) -> None:
    """Start the quiz with selected parameters"""
    if not update.callback_query:
        return

    # Get questions
    questions = quiz_manager.get_questions(subject, count)

    if not questions:
        error_text = "❌ Sorry, couldn't fetch questions. Please check if the Google Sheet is accessible and try again."
        keyboard = [[
            InlineKeyboardButton("🔄 Try Again", callback_data="start_quiz")
        ]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.callback_query.edit_message_text(
            error_text, reply_markup=reply_markup)
        return

    # Initialize user quiz data with pagination
    context.user_data['questions'] = questions
    context.user_data['current_question'] = 0
    context.user_data['current_page'] = 0  # Page 0 = questions 0-9, Page 1 = questions 10-19, etc.
    context.user_data['page_size'] = 3
    context.user_data['user_answers'] = {}
    context.user_data['subject'] = subject
    context.user_data['total_questions'] = len(questions)

    # Show first page of questions
    await show_question_page(update, context)


async def show_question_page(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show 3 questions at once with their answer buttons - much more user friendly"""
    if not context.user_data:
        return

    current_page = context.user_data.get('current_page', 0)
    page_size = context.user_data.get('page_size', 10)
    questions = context.user_data.get('questions', [])
    total_questions = context.user_data.get('total_questions', 0)
    user_answers = context.user_data.get('user_answers', {})
    
    start_q = current_page * page_size
    end_q = min(start_q + page_size, total_questions)
    
    # Build the message with 3 questions max for better UX
    message_text = f"📋 **Questions {start_q + 1}-{end_q} of {total_questions}**\n\n"
    
    keyboard = []
    
    for i in range(start_q, end_q):
        question_data = questions[i]
        question_num = i + 1
        
        # Add question text
        message_text += f"🔢 **Question {question_num}:**\n"
        message_text += f"{question_data.get('Question', '')}\n\n"
        
        # Show answer status with better formatting
        if i in user_answers:
            answer = user_answers[i]
            if answer == "SKIPPED":
                message_text += f"⏭️ **SKIPPED**\n\n"
            else:
                # Show the correct answer option text
                option_key = f'Option{answer}'
                option_text = question_data.get(option_key, '')
                message_text += f"✅ **Your answer: {answer}) {option_text}**\n\n"
        else:
            # Show options with answer buttons
            message_text += f"🅰️ A) {question_data.get('OptionA', '')}\n"
            message_text += f"🅱️ B) {question_data.get('OptionB', '')}\n"
            message_text += f"🅲️ C) {question_data.get('OptionC', '')}\n"
            message_text += f"🅳️ D) {question_data.get('OptionD', '')}\n\n"
            
            # Create answer buttons for this question - ALL IN ONE ROW
            answer_row = [
                InlineKeyboardButton(f"🅰️ A", callback_data=f"answer_A_{i}"),
                InlineKeyboardButton(f"🅱️ B", callback_data=f"answer_B_{i}"),
                InlineKeyboardButton(f"🅲️ C", callback_data=f"answer_C_{i}"),
                InlineKeyboardButton(f"🅳️ D", callback_data=f"answer_D_{i}")
            ]
            keyboard.append(answer_row)
        
        message_text += "\n" + "━" * 40 + "\n\n"
    
    # Page navigation buttons
    nav_buttons = []
    total_pages = (total_questions + page_size - 1) // page_size
    
    if current_page > 0:
        nav_buttons.append(InlineKeyboardButton("⬅️ Previous 3", callback_data=f"page_{current_page-1}"))
    if current_page < total_pages - 1:
        nav_buttons.append(InlineKeyboardButton("➡️ Next 3", callback_data=f"page_{current_page+1}"))
    
    if nav_buttons:
        keyboard.append(nav_buttons)
    
    # Finish quiz button
    keyboard.append([InlineKeyboardButton("🏆 Finish Quiz", callback_data="show_results")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.callback_query:
        await update.callback_query.edit_message_text(message_text, reply_markup=reply_markup, parse_mode='Markdown')
    elif update.message:
        await update.message.reply_text(message_text, reply_markup=reply_markup, parse_mode='Markdown')

async def show_question(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Display current question"""
    if not context.user_data:
        return

    current_q = context.user_data.get('current_question', 0)
    questions = context.user_data.get('questions', [])
    total_questions = context.user_data.get('total_questions', 0)

    if current_q >= total_questions:
        await show_results(update, context)
        return

    question_data = questions[current_q]
    question_text = quiz_manager.format_question(question_data, current_q + 1)
    question_text += f"\n\n📊 Question {current_q + 1} of {total_questions}"

    # Answer options keyboard
    keyboard = [[
        InlineKeyboardButton("🅰️ A", callback_data=f"answer_A_{current_q}"),
        InlineKeyboardButton("🅱️ B", callback_data=f"answer_B_{current_q}")
    ],
                [
                    InlineKeyboardButton(
                        "🅲️ C", callback_data=f"answer_C_{current_q}"),
                    InlineKeyboardButton("🅳️ D",
                                         callback_data=f"answer_D_{current_q}")
                ]]

    # Navigation buttons
    nav_buttons = []
    if current_q > 0:
        nav_buttons.append(
            InlineKeyboardButton("🔙 Previous Question",
                                 callback_data=f"prev_{current_q-1}"))
    
    # Always show Next Question button (skip current question)
    if current_q < len(questions) - 1:
        nav_buttons.append(
            InlineKeyboardButton("⏭️ Next Question",
                                 callback_data=f"skip_{current_q+1}"))
    
    if nav_buttons:
        keyboard.append(nav_buttons)
    
    # Back to overview button
    keyboard.append([InlineKeyboardButton("📋 Back to Overview", callback_data="back_to_overview")])

    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await update.callback_query.edit_message_text(
            question_text, reply_markup=reply_markup, parse_mode='Markdown')
    elif update.message:
        await update.message.reply_text(question_text,
                                        reply_markup=reply_markup,
                                        parse_mode='Markdown')


async def handle_answer(update: Update, context: ContextTypes.DEFAULT_TYPE,
                        answer: str, question_idx: int) -> None:
    """Handle user's answer"""
    if not update.callback_query or not context.user_data:
        return

    # Store the answer
    user_answers = context.user_data.get('user_answers', {})
    user_answers[question_idx] = answer
    context.user_data['user_answers'] = user_answers

    # Just update the page to show the answer was recorded - no verification
    page_size = context.user_data.get('page_size', 3)
    context.user_data['current_page'] = question_idx // page_size
    
    # Show updated question page immediately
    await show_question_page(update, context)


async def show_results(update: Update,
                       context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show quiz results"""
    if not context.user_data:
        return

    questions = context.user_data.get('questions', [])
    user_answers = context.user_data.get('user_answers', {})
    subject = context.user_data.get('subject', 'Unknown')
    total_questions = context.user_data.get('total_questions', 0)

    correct_count = 0
    wrong_count = 0

    # Calculate results
    for i, question in enumerate(questions):
        correct_answer = question.get('CorrectAnswer', '').upper()
        user_answer = user_answers.get(i, '').upper()

        if user_answer == correct_answer:
            correct_count += 1
        else:
            wrong_count += 1

    # Calculate percentage
    percentage = (correct_count /
                  total_questions) * 100 if total_questions > 0 else 0

    # Create results text
    results_text = f"🏆 *Quiz Results - {subject}*\n\n"
    results_text += f"📊 Total Questions: {total_questions}\n"
    results_text += f"✅ Correct Answers: {correct_count}\n"
    results_text += f"❌ Wrong Answers: {wrong_count}\n"
    results_text += f"📈 Score: {percentage:.1f}%\n\n"

    # Performance evaluation
    if percentage >= 80:
        results_text += "🌟 Excellent! Keep up the great work!"
    elif percentage >= 60:
        results_text += "👍 Good job! Keep practicing to improve."
    else:
        results_text += "💪 Keep practicing! You'll get better with time."

    # Action buttons
    keyboard = [[
        InlineKeyboardButton("🔄 Take Another Quiz", callback_data="start_quiz")
    ],
                [
                    InlineKeyboardButton("📝 Review Answers",
                                         callback_data="review_answers")
                ]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await update.callback_query.edit_message_text(
            results_text, reply_markup=reply_markup, parse_mode='Markdown')
    elif update.message:
        await update.message.reply_text(results_text,
                                        reply_markup=reply_markup,
                                        parse_mode='Markdown')


async def review_answers(update: Update,
                         context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show detailed answer review"""
    if not update.callback_query or not context.user_data:
        return

    questions = context.user_data.get('questions', [])
    user_answers = context.user_data.get('user_answers', {})

    review_text = "📝 *Answer Review:*\n\n"

    for i, question in enumerate(questions[:5]):  # Show first 5 for brevity
        correct_answer = question.get('CorrectAnswer', '').upper()
        user_answer = user_answers.get(i, '').upper()
        is_correct = user_answer == correct_answer

        review_text += f"*Q{i+1}:* {question.get('Question', '')[:50]}...\n"
        review_text += f"Your answer: {user_answer} {'✅' if is_correct else '❌'}\n"
        review_text += f"Correct answer: {correct_answer}\n\n"

    if len(questions) > 5:
        review_text += f"... and {len(questions) - 5} more questions.\n"

    keyboard = [[
        InlineKeyboardButton("🔄 Take Another Quiz", callback_data="start_quiz")
    ]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.callback_query.edit_message_text(review_text,
                                                  reply_markup=reply_markup,
                                                  parse_mode='Markdown')


async def button_handler(update: Update,
                         context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle all button callbacks"""
    if not update.callback_query:
        return

    query = update.callback_query
    await query.answer()

    data = query.data
    if not data:
        return

    if data == "start_quiz":
        await show_subject_menu(update, context)

    elif data.startswith("subject_"):
        subject = data.replace("subject_", "")
        await show_count_menu(update, context, subject)

    elif data.startswith("count_"):
        parts = data.replace("count_", "").split("_")
        subject = parts[0]
        count = int(parts[1])
        await start_quiz(update, context, subject, count)

    elif data.startswith("answer_"):
        parts = data.split("_")
        answer = parts[1]
        question_idx = int(parts[2])
        await handle_answer(update, context, answer, question_idx)

    elif data.startswith("next_"):
        question_idx = int(data.replace("next_", ""))
        if context.user_data:
            context.user_data['current_question'] = question_idx
        await show_question(update, context)

    elif data.startswith("prev_"):
        question_idx = int(data.replace("prev_", ""))
        if context.user_data:
            context.user_data['current_question'] = question_idx
        await show_question(update, context)

    elif data.startswith("skip_"):
        question_idx = int(data.replace("skip_", ""))
        if context.user_data:
            # Mark current question as skipped (no answer recorded)
            current_q = context.user_data.get('current_question', 0)
            user_answers = context.user_data.get('user_answers', {})
            user_answers[current_q] = "SKIPPED"
            context.user_data['user_answers'] = user_answers
            # Move to next question
            context.user_data['current_question'] = question_idx
        await show_question(update, context)

    elif data.startswith("page_"):
        page_num = int(data.replace("page_", ""))
        if context.user_data:
            context.user_data['current_page'] = page_num
        await show_question_page(update, context)

    elif data.startswith("goto_"):
        question_idx = int(data.replace("goto_", ""))
        if context.user_data:
            context.user_data['current_question'] = question_idx
        await show_question(update, context)

    elif data == "back_to_overview":
        if context.user_data:
            # Update current page based on current question
            current_q = context.user_data.get('current_question', 0)
            page_size = context.user_data.get('page_size', 10)
            context.user_data['current_page'] = current_q // page_size
        await show_question_page(update, context)

    elif data == "show_results":
        await show_results(update, context)

    elif data == "review_answers":
        await review_answers(update, context)


def main():
    """Start the bot"""
    if not BOT_TOKEN or BOT_TOKEN == 'your_bot_token_here':
        logger.warning(
            "BOT_TOKEN not configured. Please set BOT_TOKEN environment variable."
        )
        logger.info(
            "The bot will not work without a valid Telegram bot token from @BotFather"
        )
        return

    if not GOOGLE_SHEETS_URL:
        logger.info(
            "GOOGLE_SHEETS_URL not configured. Using sample questions for demonstration."
        )

    # Create application
    application = Application.builder().token(BOT_TOKEN).build()

    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_handler))

    logger.info("Bot started successfully!")

    # Run the bot
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
