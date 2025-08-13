import requests
from datetime import datetime, timedelta, date
from models import HabitLog, Habit
from app import db
from flask import current_app
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail


def get_quote():
    """
    Fetch a motivational quote from the ZenQuotes API.
    Returns a quote and its author, or a default message if the API call fails.
    """
    try:
        response = requests.get("https://zenquotes.io/api/random", timeout=5)
        if response.ok:
            data = response.json()[0]
            return f"{data['q']} — {data['a']}"
        else:
            return "Stay motivated! — Unknown"
    except Exception as e:
        print(f"Quote fetch error: {e}")
        return "Stay motivated! — Unknown"

def ensure_weekly_habitlogs(user_id):
    """
    Ensure that habit logs are created for the current week for a given user.
    This function checks each habit's frequency and creates logs for the days
    the habit is scheduled.
    """
    today = date.today()
    start_of_week = today - timedelta(days=today.weekday())  # Monday
    days_map = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']

    #from models import Habit, HabitLog  # Import models here to avoid circular imports
    habits = Habit.query.filter_by(user_id=user_id).all()

    for habit in habits:
        scheduled_days = habit.frequency.split(',')  # e.g., ["mon", "wed", "fri"]

        for i, day in enumerate(days_map):
            if day in scheduled_days:
                log_date = start_of_week + timedelta(days=i)

                # Check if HabitLog already exists
                existing = HabitLog.query.filter_by(habit_id=habit.id, date=log_date).first()
                if not existing:
                    new_log = HabitLog(
                        date=log_date,
                        status="unchecked",
                        habit_id=habit.id
                    )
                    db.session.add(new_log)

    db.session.commit()

def checkboxes(logs):
    """
    Generate a dictionary of checkbox states for habit logs.
    Returns a dictionary where keys represent the habit log and its state.
    """
    checks = {}
    for log in logs:
        day_key = log.date.strftime('%a').lower()  # e.g. "mon"
        key = f"{day_key} {log.habit_id}"

        checks[key] = "checked" if log.status == "checked" else ""
        checks[f"{key}_id"] = log.id  # << this part is missing in your output
    return checks

def send_reminder_email(to_email, user_name):
    """
    Send a weekly reminder email to the user using the SendGrid API.
    """
    message = Mail(
        from_email='ivkadachevalover@abv.bg',
        to_emails=to_email,
        subject='🟡 Weekly Habit Reminder',
        html_content=f'''
            <p>Hi {user_name},</p>
            <p>This is your weekly reminder to stay on track with your habits!</p>
            <p>Open the app and check your progress 🗓️</p>
            <br>
            <p>— The Habit Tracker Team</p>
        '''
    )
    try:
        api_key = current_app.config['SENDGRID_API_KEY']
        sg = SendGridAPIClient(api_key)
        response = sg.send(message)
        print(f"Email sent to {to_email} — Status: {response.status_code}")
    except Exception as e:
        print(f"Error sending email to {to_email}: {e}")


def calculate_weekly_completion(user_id):
    """
    Calculate the weekly completion percentage for all habits of a user.
    Returns the percentage of completed habit logs for the current week.
    """
    today = date.today()
    start_of_week = today - timedelta(days=today.weekday())  # Monday
    end_of_week = start_of_week + timedelta(days=6)

    habits = Habit.query.filter_by(user_id=user_id).all()
    total = 0
    completed = 0

    for habit in habits:
        logs = HabitLog.query.filter(
            HabitLog.habit_id == habit.id,
            HabitLog.date >= start_of_week,
            HabitLog.date <= end_of_week
        ).all()
        for log in logs:
            total += 1
            if log.status == 'checked' or log.status == 'completed':  # adapt to your values
                completed += 1

    if total == 0:
        return 0
    return round((completed / total) * 100)

def weekly_streak_progress(habit):
    """
    Calculate the weekly streak progress for a given habit.
    Returns the number of completed logs and the total logs for the current week.
    """
    today = date.today()
    start_of_week = today - timedelta(days=today.weekday())
    end_of_week = start_of_week + timedelta(days=6)

    logs = HabitLog.query.filter(
        HabitLog.habit_id == habit.id,
        HabitLog.date >= start_of_week,
        HabitLog.date <= end_of_week
    ).all()

    total = len(logs)
    completed = sum(1 for log in logs if log.status == 'checked')  # or 'completed' if you use that

    return completed, total