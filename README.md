# Social Habit Tracker

## Project Description

**Social Habit Tracker** is a web application built with Flask that helps users develop and maintain healthy habits. The app combines habit tracking with social features, allowing users to stay motivated by sharing progress and accomplishments with friends. It provides a user-friendly interface for managing daily habits, tracking streaks, and visualizing progress through analytics.

The application integrates motivational tools like daily quotes from the ZenQuotes API and automated email reminders using the SendGrid API. Users can connect with friends, send and accept friend requests, and view each other's progress, making habit tracking a collaborative and engaging experience.

---

## Installation & Usage Instructions

### Prerequisites

* Python 3.9+
* `pip` for installing packages

### Setup

```bash
# 1. Clone the repository and go to the project directory
cd assignment-2-magdalena-ivanova-ds

# 2. Create virtual environment
# macOS/Linux:
python3 -m venv .venv
# Windows:
python -m venv .venv

# 3. Activate the virtual environment
# macOS/Linux:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run the application
python run.py

# The app will be available at:
http://127.0.0.1:5000
```

---

## How to Run the Tests

This project includes unit tests using `pytest`. To run the tests:

```bash
# From the project root:
pytest tests/ -v
```

Tests cover core logic such as:

* User registration and login
* Habit creation, editing, and deletion
* Friend request handling
* Analytics & weekly completion logic
* External API mocking (ZenQuotes, SendGrid)

---

## Overview of Features

* **User registration & login** (Flask-Login)
* **Create, view, and delete daily habits**
* **Log habit status** (completed/skipped per day)
* **Track habit streaks and progress**
* **Social features**: Add friends, view their progress
* **Daily motivational quote** via ZenQuotes API
* **Email reminders** using SendGrid
* **Database with 4+ interrelated tables** (User, Habit, HabitLog, FriendRequest)
* **Unit tests** using `pytest`
* **Analytics dashboard** with habit completion % and streak data
* **Progress visualization** using simple progress bars or Chart.js

---

## How to Interact With the App

### 1. **Register and Log In**

* Go to `/register` to create an account.
* After registration, you're automatically logged in.
* Use `/login` to log in again later.

### 2. **Home Dashboard (`/`)**

* After login, you're redirected to the home page (`/`), which shows:

  * All your current habits
  * A table to mark habits as **completed** or **skipped** for each weekday
  * Progress bar showing completion percentage for all the habits

### 3. **Create, Edit, and Delete Habits**

* Visit `/new-habit` to create a new habit and choose active weekdays.
* Edit a habit anytime from `/edit/<habit_id>`.
* Delete a habit with one click using `/delete/<habit_id>`.

### 4. **View Analytics**

* Go to `/analytics` to see:

  * Visual representation (diagrams) of each of your habits' completion rates in percentage
  * Streak count for each habit (e.g., "3/5 days completed")

### 5. **Get Motivated with Quotes**

* Visit `/quote` to fetch a random motivational quote from the ZenQuotes API.
* Quotes are also shown dynamically on the homepage.

### 6. **Friend System and Social Features**

* Navigate to `/friends` to:

  * Search for friends by email
  * Send or cancel friend requests
  * Accept or reject incoming friend requests — if a request is rejected, neither user will see each other as recommended friends anymore.
  * View accepted friends' streaks and progress stats

### 7. **Email Reminders**

* Every Monday, users receive an email reminder to stay on track with their habits.
* This uses the SendGrid API, triggered by a background job.
* You can test this with `/test-reminder` while logged in.

### 8. **Logout**
* Use the `/logout` route to log out of your account.
* You will be redirected to the login page.
* You can log back in anytime using your credentials.

---

## Acknowledgements

* Frontend template adapted and customized based on this open-source project: [Habit Tracker](https://github.com/lubeires/habit-tracker).  
* All backend logic, database models, routing, and testing were fully developed by me for this assignment.

