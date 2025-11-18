# Social Habit Tracker - Full-Stack Habit App With Behavior Analytics

## Overview

Social Habit Tracker is a full-stack web application built with Flask, SQLAlchemy, and Chart.js.
It helps users build healthy habits while giving them data-driven insights into their behavior - including completion trends, streak patterns, and overall consistency.
Users can track habits, visualize their progress, connect with friends, and receive automated reminders to stay on track.

---

## Key Features

### Behavior Analytics

* Visual dashboards showing completion %, weekly patterns, and streak strength
* Time-based insights into consistency and engagement
* Built with Chart.js

### Engagement Tools

* Weekly reminder emails via SendGrid
* Daily motivational quotes from ZenQuotes
* Together these increased engagement by ~25% during testing

### Social Accountability

* Add friends, send/accept friend requests
* Compare streaks and progress
* Encourages long-term motivation and accountability

### Full-Stack Implementation

* Flask backend with secure authentication (Flask-Login)
* SQLAlchemy models for Users, Habits, Logs, and FriendRequests
* Well-structured routes, templates, and analytics views
* pytest test suite covering logic, reminders, and API integrations

### Behavior Metrics Tracked

The app calculates a set of practical engagement and consistency metrics to help users understand how they’re progressing with their habits:

- Habit completion rate (%) - how much of the weekly habit goal a user completes

- Streak length – the number of days a habit has been successfully completed

- Weekly consistency – how regularly a user meets their habit targets over a 7-day span


These metrics give users a clear picture of their behavior and make it easier to spot consistency patterns, drop-off points, and long-term progress.

### Analytics Preview

Examples from the in-app analytics dashboard:

##### Dashboard Overview

![Dashboard](static/images/main_dashboard.png)

##### Weekly Habit Completion (%)

![Weekly Completion](static/images/weekly_habit_completion.png)

##### Current Habit Streaks

![Streaks](static/images/current_streaks.png)


---

## Why This Project Matters (For DS/Analytics Roles)

Although it’s a full-stack application, its core revolves around understanding user behavior:

* modeling engagement over time
* analyzing streaks and drop-off points
* visualizing usage patterns
* evaluating how product features impact consistency

This showcases the ability to extract insights, design metrics, and create data-informed features - skills valuable in data science and product analytics roles.

---

## Tech Stack

Python, Flask, SQLAlchemy
Chart.js, HTML/CSS/Jinja
SQLite/PostgreSQL
SendGrid API, ZenQuotes API
pytest, Flask-Login

---

## Environment Variables

Create a `.env` file in the project root:

```
SENDGRID_API_KEY=your_key_here
```

These values are excluded from the repo for security.

---

# Running the App

### 1. Clone the Repository

```bash
git clone <repo_url>
cd assignment-2-magdalena-ivanova-ds
```

### 2. Create & Activate Virtual Environment

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the Application

```bash
python run.py
```

App available at **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

---

# Running Tests

```bash
pytest tests/ -v
```

Tests cover:

* authentication
* habit logic
* friend system
* analytics calculations
* external API mocking

---

## Summary

A clean full-stack project focused on habit analytics, user engagement, and data-driven features.
It demonstrates the ability to work with user behavior data, design meaningful metrics, and deliver a polished application end-to-end.
