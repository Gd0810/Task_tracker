from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.db.models import Count, Q
import json
import datetime
import calendar

from .models import MainTask, SubTask, DailyLog
from .forms import MainTaskForm, SubTaskForm


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'tasks/register.html', {'form': form})


@login_required
def dashboard(request):
    main_tasks = MainTask.objects.filter(user=request.user).prefetch_related('subtasks')
    today = timezone.now().date()

    # Stats
    total_tasks = main_tasks.count()
    active_tasks = main_tasks.filter(start_date__lte=today, end_date__gte=today).count()

    # Today's completion
    today_logs = DailyLog.objects.filter(
        subtask__main_task__user=request.user,
        date=today
    )
    today_total = today_logs.count()
    today_done = today_logs.filter(completed=True).count()

    context = {
        'main_tasks': main_tasks,
        'today': today,
        'total_tasks': total_tasks,
        'active_tasks': active_tasks,
        'today_total': today_total,
        'today_done': today_done,
    }
    return render(request, 'tasks/dashboard.html', context)


@login_required
def create_task(request):
    if request.method == 'POST':
        form = MainTaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            return redirect('task_detail', pk=task.pk)
    else:
        form = MainTaskForm()
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Create New Task'})


@login_required
def edit_task(request, pk):
    task = get_object_or_404(MainTask, pk=pk, user=request.user)
    if request.method == 'POST':
        form = MainTaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            return redirect('task_detail', pk=task.pk)
    else:
        form = MainTaskForm(instance=task)
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Edit Task', 'task': task})


@login_required
def delete_task(request, pk):
    task = get_object_or_404(MainTask, pk=pk, user=request.user)
    if request.method == 'POST':
        task.delete()
        return redirect('dashboard')
    return render(request, 'tasks/confirm_delete.html', {'task': task})


@login_required
def task_detail(request, pk):
    task = get_object_or_404(MainTask, pk=pk, user=request.user)
    today = timezone.now().date()

    # Get current month for display (allow switching via query param)
    year = int(request.GET.get('year', today.year))
    month = int(request.GET.get('month', today.month))

    # Clamp to task date range
    view_date = datetime.date(year, month, 1)
    task_start = task.start_date
    task_end = task.end_date

    # Generate calendar days for this month
    cal = calendar.monthcalendar(year, month)
    month_start = datetime.date(year, month, 1)
    last_day = calendar.monthrange(year, month)[1]
    month_end = datetime.date(year, month, last_day)

    # Get all logs for this task in this month
    logs = DailyLog.objects.filter(
        subtask__main_task=task,
        date__gte=month_start,
        date__lte=month_end
    ).select_related('subtask')

    # Build a dict: {date: {subtask_id: log}}
    log_map = {}
    for log in logs:
        if log.date not in log_map:
            log_map[log.date] = {}
        log_map[log.date][log.subtask_id] = log

    subtasks = list(task.subtasks.all())

    # Build calendar data
    calendar_data = []
    for week in cal:
        week_data = []
        for day in week:
            if day == 0:
                week_data.append(None)
            else:
                date = datetime.date(year, month, day)
                in_range = task_start <= date <= task_end
                is_future = date > today
                day_logs = log_map.get(date, {})
                completed_count = sum(1 for log in day_logs.values() if log.completed)
                total = len(subtasks)
                week_data.append({
                    'day': day,
                    'date': date,
                    'in_range': in_range,
                    'is_future': is_future,
                    'is_today': date == today,
                    'completed': completed_count,
                    'total': total,
                    'logs': {st.id: day_logs.get(st.id) for st in subtasks},
                })
        calendar_data.append(week_data)

    # Prev/next month
    prev_month = month - 1 if month > 1 else 12
    prev_year = year if month > 1 else year - 1
    next_month = month + 1 if month < 12 else 1
    next_year = year if month < 12 else year + 1

    # Chart data: daily completion rate for last 30 days
    chart_end = min(today, task_end)
    chart_start = max(task_start, chart_end - datetime.timedelta(days=29))
    chart_dates = []
    chart_completion = []
    d = chart_start
    while d <= chart_end:
        chart_dates.append(d.strftime('%b %d'))
        day_logs_count = DailyLog.objects.filter(
            subtask__main_task=task, date=d, completed=True
        ).count()
        pct = round((day_logs_count / len(subtasks)) * 100) if subtasks else 0
        chart_completion.append(pct)
        d += datetime.timedelta(days=1)

    # Per-subtask completion
    subtask_stats = []
    for st in subtasks:
        done = DailyLog.objects.filter(subtask=st, completed=True).count()
        subtask_stats.append({
            'subtask': st,
            'done': done,
            'pct': st.completion_percentage(),
        })

    context = {
        'task': task,
        'subtasks': subtasks,
        'calendar_data': calendar_data,
        'today': today,
        'year': year,
        'month': month,
        'month_name': calendar.month_name[month],
        'prev_month': prev_month,
        'prev_year': prev_year,
        'next_month': next_month,
        'next_year': next_year,
        'chart_dates': json.dumps(chart_dates),
        'chart_completion': json.dumps(chart_completion),
        'subtask_stats': subtask_stats,
    }
    return render(request, 'tasks/task_detail.html', context)


@login_required
def day_detail(request, pk, date_str):
    """Show all subtasks for a specific day with checkboxes"""
    task = get_object_or_404(MainTask, pk=pk, user=request.user)
    date = datetime.date.fromisoformat(date_str)
    subtasks = task.subtasks.all()

    logs = {}
    for st in subtasks:
        log, _ = DailyLog.objects.get_or_create(subtask=st, date=date)
        logs[st.id] = log

    context = {
        'task': task,
        'date': date,
        'subtasks': subtasks,
        'logs': logs,
    }
    return render(request, 'tasks/day_detail.html', context)


@login_required
@require_POST
def toggle_log(request):
    """AJAX endpoint to toggle a daily log"""
    data = json.loads(request.body)
    subtask_id = data.get('subtask_id')
    date_str = data.get('date')
    completed = data.get('completed', False)

    subtask = get_object_or_404(SubTask, id=subtask_id, main_task__user=request.user)
    date = datetime.date.fromisoformat(date_str)

    log, created = DailyLog.objects.get_or_create(subtask=subtask, date=date)
    log.completed = completed
    log.save()

    # Return updated stats
    task = subtask.main_task
    day_logs = DailyLog.objects.filter(subtask__main_task=task, date=date)
    done = day_logs.filter(completed=True).count()
    total = task.subtasks.count()

    return JsonResponse({
        'success': True,
        'completed': log.completed,
        'day_done': done,
        'day_total': total,
        'day_pct': round((done / total) * 100) if total else 0,
        'task_completion': task.completion_percentage,
    })


@login_required
def add_subtask(request, pk):
    task = get_object_or_404(MainTask, pk=pk, user=request.user)
    if request.method == 'POST':
        form = SubTaskForm(request.POST)
        if form.is_valid():
            subtask = form.save(commit=False)
            subtask.main_task = task
            subtask.order = task.subtasks.count()
            subtask.save()
            return redirect('task_detail', pk=task.pk)
    else:
        form = SubTaskForm()
    return render(request, 'tasks/subtask_form.html', {'form': form, 'task': task})


@login_required
def delete_subtask(request, pk):
    subtask = get_object_or_404(SubTask, pk=pk, main_task__user=request.user)
    task_pk = subtask.main_task.pk
    if request.method == 'POST':
        subtask.delete()
    return redirect('task_detail', pk=task_pk)


@login_required
def analytics(request):
    """Overall analytics across all tasks"""
    tasks = MainTask.objects.filter(user=request.user).prefetch_related('subtasks')
    today = timezone.now().date()

    task_data = []
    for task in tasks:
        task_data.append({
            'title': task.title,
            'color': task.color,
            'completion': task.completion_percentage,
            'progress': task.progress_percentage,
            'start': task.start_date.strftime('%b %d, %Y'),
            'end': task.end_date.strftime('%b %d, %Y'),
            'duration': task.duration_display,
        })

    # Weekly trend (last 7 days across all tasks)
    week_dates = []
    week_completion = []
    for i in range(6, -1, -1):
        d = today - datetime.timedelta(days=i)
        week_dates.append(d.strftime('%a'))
        subtask_count = SubTask.objects.filter(main_task__user=request.user,
                                               main_task__start_date__lte=d,
                                               main_task__end_date__gte=d).count()
        done = DailyLog.objects.filter(
            subtask__main_task__user=request.user,
            date=d, completed=True
        ).count()
        pct = round((done / subtask_count) * 100) if subtask_count else 0
        week_completion.append(pct)

    context = {
        'tasks': tasks,
        'task_data_json': json.dumps(task_data),
        'week_dates': json.dumps(week_dates),
        'week_completion': json.dumps(week_completion),
        'today': today,
    }
    return render(request, 'tasks/analytics.html', context)
