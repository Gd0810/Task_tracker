# 🎯 TaskTracker — Daily Habit & Goal Tracker

A smart Django-based task tracker with **main tasks**, **subtasks**, **daily checkbox logging**, and **data visualizations**.

---

## ✨ Features

- **Main Tasks** with start/end dates (e.g., "Gym Plan — 6 months")
- **Subtasks** per main task (e.g., Push Ups, Pull Ups, Weight Lifting)
- **Monthly Calendar View** — click any day to log your subtasks
- **Daily Checkboxes** — tick each subtask as done for that day
- **Color-coded Calendar** — ✅ green (all done), 🟡 yellow (partial), 🔴 red (missed)
- **Progress Charts** — daily completion rate (line chart), subtask breakdown (bar chart)
- **Analytics Page** — weekly trends, donut charts, task comparison
- **Multi-user** — each user sees only their own tasks
- **Responsive dark UI**

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip

### Option A — Linux/Mac
```bash
cd tasktracker
chmod +x setup_and_run.sh
./setup_and_run.sh
```

### Option B — Windows
```
Double-click setup_and_run.bat
```

### Option C — Manual
```bash
cd tasktracker
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # optional
python manage.py runserver
```

Then open **http://127.0.0.1:8000** in your browser.

---

## 📱 How to Use

### 1. Register / Login
- Go to `http://127.0.0.1:8000/register/` to create an account
- Or login with an existing account

### 2. Create a Main Task
- Click **"+ New Main Task"** on the dashboard
- Enter a title (e.g., "Gym Workout Plan")
- Pick a color tag
- Set **Start Date** and **End Date** (e.g., 6 months span)
- The duration will be auto-calculated and shown

### 3. Add Subtasks
- Open your task → click **"+ Add Subtask"**
- Add each subtask (e.g., Push Ups, Pull Ups, Weight Lifting)

### 4. Log Daily Progress
- On the dashboard click **"✅ Today's Log"** on any task
- Or click on a day in the **calendar view**
- Check/uncheck each subtask for that day
- Use **"Mark All Done"** for quick completion

### 5. View Progress
- **Calendar**: Color-coded monthly view of all your logged days
- **Charts**: Daily completion rate line chart + subtask bar chart
- **Analytics**: Overall stats, weekly trend, task comparison

---

## 🗂 Project Structure

```
tasktracker/
├── manage.py
├── requirements.txt
├── setup_and_run.sh
├── setup_and_run.bat
├── tasktracker/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── tasks/
    ├── models.py          # MainTask, SubTask, DailyLog
    ├── views.py           # All views
    ├── forms.py           # Task & Subtask forms
    ├── urls.py            # URL routing
    ├── admin.py           # Django admin
    ├── templatetags/
    │   └── task_extras.py # Custom template filters
    ├── migrations/
    │   └── 0001_initial.py
    └── templates/tasks/
        ├── base.html
        ├── login.html
        ├── register.html
        ├── dashboard.html
        ├── task_detail.html   # Calendar + charts
        ├── day_detail.html    # Daily checkbox log
        ├── task_form.html
        ├── subtask_form.html
        ├── confirm_delete.html
        └── analytics.html
```

---

## 📊 Data Models

```
User
 └── MainTask (title, color, start_date, end_date)
      └── SubTask (title, description, order)
           └── DailyLog (date, completed)  ← one per day per subtask
```

---

## 🔧 Admin Panel

Visit `http://127.0.0.1:8000/admin/` with your superuser credentials to manage all data directly.

---

## 📦 Tech Stack

- **Backend**: Django 4.2 (Python)
- **Database**: SQLite (zero config)
- **Charts**: Chart.js 4.4 (CDN)
- **Frontend**: Pure HTML/CSS (no framework needed)
- **Auth**: Django built-in auth system
