from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import login_user, logout_user, login_required, current_user
from models import User, Habit, HabitLog, db, FriendRequest
from utils import get_quote, checkboxes, send_reminder_email, calculate_weekly_completion, ensure_weekly_habitlogs, weekly_streak_progress
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date
from sqlalchemy import or_, and_

bp = Blueprint('main', __name__)

DAYS = {
    'mon': 'Monday',
    'tue': 'Tuesday',
    'wed': 'Wednesday',
    'thu': 'Thursday',
    'fri': 'Friday',
    'sat': 'Saturday',
    'sun': 'Sunday'
}


@bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    """
    Display the homepage with the user's habits and allow updates to habit logs.
    """
    name = current_user.name
    habits = Habit.query.filter_by(user_id=current_user.id).all()
    formatted_date = date.today().strftime("%d %B, %Y")

    ensure_weekly_habitlogs(current_user.id)

    if request.method == "POST":
        data = request.json

        if data.get("type") == "clear":
            HabitLog.query.filter(
                HabitLog.habit_id.in_([habit.id for habit in habits])
            ).delete()
        elif data.get("type") == "update":
            checkbox = HabitLog.query.get_or_404(data.get("id"))
            checkbox.status = data.get("status")

        db.session.commit()
        return jsonify({"success": True})

    logs = HabitLog.query.join(Habit).filter(Habit.user_id == current_user.id).all()
    checks = checkboxes(logs)

    streaks = {
        habit.id: weekly_streak_progress(habit)
        for habit in habits
    }

    return render_template(
        "index.html",
        name=name,
        days=DAYS,
        habits=habits,
        date=formatted_date,
        checks=checks,
        streaks=streaks,
    )


@bp.route('/register', methods=['GET', 'POST'])
def signup():
    """
    Handle user registration by creating a new account.
    """
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        name = request.form.get('name')

        # Validate form data
        if not email or not password or not name:
            flash('Email, name and password are required.')
            return redirect(url_for('main.signup'))

        if User.query.filter_by(email=email).first():
            flash('Email already exists.')
            return redirect(url_for('main.signup'))

        hashed_password = generate_password_hash(password)
        new_user = User(email=email, password=hashed_password, name=name)
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        session["user_id"] = new_user.id
        return redirect(url_for('main.index'))
    return render_template('register.html')


@bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    Handle user login by verifying credentials.
    """
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('main.index'))
        flash('Invalid credentials.')
    return render_template('login.html')


@bp.route('/logout')
@login_required
def logout():
    """
    Log out the current user and redirect to the homepage.
    """
    logout_user()
    return redirect(url_for('main.index'))


@bp.route('/habits')
@login_required
def habits():
    """
    Display all habits for the current user.
    """
    habits = Habit.query.filter_by(user_id=current_user.id).all()
    return render_template('habits.html', habits=habits, days=DAYS)


@bp.route('/new-habit', methods=['GET', 'POST'])
@login_required
def new_habit():
    """
    Allow the user to create a new habit.
    """
    if request.method == 'POST':
        name = request.form['name']
        frequency = ",".join(request.form.getlist('frequency'))

        habit = Habit(name=name, frequency=frequency, user_id=current_user.id)
        db.session.add(habit)
        db.session.commit()
        return redirect(url_for('main.habits'))
    return render_template('new-habit.html', days=DAYS)


@bp.route('/edit/<int:habit_id>', methods=['GET', 'POST'])
@login_required
def edit_habit(habit_id):
    """
    Allow the user to edit an existing habit.
    """
    habit = Habit.query.get_or_404(habit_id)

    if habit.user_id != current_user.id:
        flash("You can't edit this habit.")
        return redirect(url_for('main.habits'))

    if request.method == 'POST':
        habit.name = request.form['name']
        habit.frequency = ",".join(request.form.getlist('frequency'))
        db.session.commit()
        return redirect(url_for('main.habits'))

    # Prepare frequency checks for the template
    freq_dict = {day: 'checked' if day in habit.frequency.split(',') else '' for day in DAYS}

    return render_template('edit.html', habit=habit, days=DAYS, habit_frequency=freq_dict)


@bp.route('/delete/<int:habit_id>')
@login_required
def delete_habit(habit_id):
    """
    Delete a habit and its associated logs.
    """
    habit = Habit.query.get_or_404(habit_id)

    if habit.user_id != current_user.id:
        flash("You can't delete this habit.")
        return redirect(url_for('main.habits'))

    # Delete associated logs first
    HabitLog.query.filter_by(habit_id=habit_id).delete()
    db.session.delete(habit)
    db.session.commit()
    return redirect(url_for('main.habits'))


@bp.route('/quote')
def quote():
    """
    Fetch a motivational quote from the ZenQuotes API.
    """
    full_quote = get_quote()
    if "—" in full_quote:
        quote_data = full_quote.split(" — ")
        return jsonify({"quote": quote_data[0], "author": quote_data[1]})
    else:
        return jsonify({"quote": full_quote, "author": "Unknown"})


@bp.route("/test-reminder")
@login_required
def test_reminder():
    """
    Send a test reminder email to the current user.
    """
    try:
        send_reminder_email(current_user.email, current_user.name)
        flash("Test reminder email sent to your inbox.")
    except Exception as e:
        flash(f"Failed to send email: {e}")

    return redirect(url_for('main.index'))

@bp.route('/friends', methods=['GET', 'POST'])
@login_required
def friends():
    """
    Display the user's friends and handle friend requests.
    """
    if request.method == 'POST':
        email = request.form.get('email')
        user = User.query.filter_by(email=email).first()

        if not user:
            flash("User not found.")
        elif user.id == current_user.id:
            flash("You can't add yourself.")
        else:
            # Check if request already exists in either direction
            existing = FriendRequest.query.filter(
                or_(
                    and_(FriendRequest.sender_id == current_user.id, FriendRequest.receiver_id == user.id),
                    and_(FriendRequest.sender_id == user.id, FriendRequest.receiver_id == current_user.id)
                )
            ).first()

            # Remove old accepted/rejected request if trying again
            if existing and existing.status != 'pending':
                db.session.delete(existing)
                db.session.commit()
                existing = None

            if existing:
                flash("Friend request already sent or pending.")
            else:
                req = FriendRequest(sender_id=current_user.id, receiver_id=user.id)
                db.session.add(req)
                db.session.commit()
                flash("Friend request sent.")

        return redirect(url_for('main.friends'))

    # Current friends
    friends = current_user.friends

    # Incoming/outgoing friend requests
    incoming_requests = FriendRequest.query.filter_by(receiver_id=current_user.id, status='pending').all()
    outgoing_requests = FriendRequest.query.filter_by(sender_id=current_user.id, status='pending').all()

    # Get all friend request relations involving current_user (sender or receiver)
    all_related_requests = FriendRequest.query.filter(
        or_(
            FriendRequest.sender_id == current_user.id,
            FriendRequest.receiver_id == current_user.id
        )
    ).all()

    # Gather IDs from all related requests (to exclude from recommendations)
    excluded_ids = set()
    for req in all_related_requests:
        excluded_ids.add(req.sender_id)
        excluded_ids.add(req.receiver_id)
    excluded_ids.discard(current_user.id)  # don't exclude self

    # Final recommended users: not self, not friend, not already requested either way
    recommended_users = User.query.filter(
        User.id != current_user.id,
        ~User.id.in_([f.id for f in friends]),
        ~User.id.in_(excluded_ids)
    ).all()

    # Friends' habit data
    habits_by_friend = {
        friend.id: Habit.query.filter_by(user_id=friend.id).all()
        for friend in friends
    }

    completion_by_friend = {
        friend.id: calculate_weekly_completion(friend.id)
        for friend in friends
    }

    return render_template(
        "friends.html",
        friends=friends,
        incoming_requests=incoming_requests,
        outgoing_requests=outgoing_requests,
        recommendations=recommended_users,
        habits_by_friend=habits_by_friend,
        completion_by_friend=completion_by_friend
    )

@bp.route('/friend-request/<int:request_id>/<action>')
@login_required
def handle_friend_request(request_id, action):
    """
    Handle accepting or rejecting a friend request.
    """
    req = FriendRequest.query.get_or_404(request_id)
    if req.receiver_id != current_user.id:
        flash("Not authorized.")
        return redirect(url_for('main.friends'))

    if action == 'accept':
        req.status = 'accepted'
        sender = User.query.get(req.sender_id)
        receiver = User.query.get(req.receiver_id)

        # Prevent self-friending
        if sender.id == receiver.id:
            flash("You cannot be friends with yourself.")
            return redirect(url_for('main.friends'))

        # Add each other as friends if not already
        if sender not in receiver.friends:
            receiver.friends.append(sender)
        if receiver not in sender.friends:
            sender.friends.append(receiver)

        db.session.commit()
        flash("Friend request accepted.")

    elif action == 'reject':
        req.status = 'rejected'
        db.session.commit()
        flash("Friend request rejected.")

    return redirect(url_for('main.friends'))


@bp.route('/remove-friend/<int:friend_id>', methods=['POST'])
@login_required
def remove_friend(friend_id):
    """
    Remove a friend from the user's friend list.
    """
    friend = User.query.get_or_404(friend_id)

    # Remove each other from friends
    if friend in current_user.friends:
        current_user.friends.remove(friend)
    if current_user in friend.friends:
        friend.friends.remove(current_user)

    # Remove accepted friend request record if it exists
    req = FriendRequest.query.filter(
        or_(
            and_(FriendRequest.sender_id == current_user.id, FriendRequest.receiver_id == friend.id),
            and_(FriendRequest.sender_id == friend.id, FriendRequest.receiver_id == current_user.id)
        ),
        FriendRequest.status == 'accepted'
    ).first()

    if req:
        db.session.delete(req)

    db.session.commit()
    flash(f"You removed {friend.name} as a friend.")
    return redirect(url_for('main.friends'))

@bp.route('/cancel-request/<int:request_id>', methods=['POST'])
@login_required
def cancel_request(request_id):
    """
    Cancel a friend request sent by the user.
    """
    req = FriendRequest.query.get_or_404(request_id)

    # Only the sender can cancel their request
    if req.sender_id != current_user.id:
        flash("You can't cancel this request.")
        return redirect(url_for('main.friends'))

    db.session.delete(req)
    db.session.commit()
    flash("Friend request cancelled.")
    return redirect(url_for('main.friends'))

@bp.route('/analytics')
@login_required
def analytics():
    """
    Display analytics for the user's habits, including completion percentages and streaks.
    """
    habits = Habit.query.filter_by(user_id=current_user.id).all()

    labels = []
    percentages = []
    streaks = []

    for habit in habits:
        completed, total = weekly_streak_progress(habit)
        percent = round((completed / total) * 100, 1) if total else 0
        labels.append(habit.name)
        percentages.append(percent)
        streaks.append(f"{completed}/{total}")

    return render_template('analytics.html',
                           labels=labels,
                           percentages=percentages,
                           streaks=streaks)



