from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import datetime


class MainTask(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='main_tasks')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    color = models.CharField(max_length=7, default='#6366f1')  # hex color
    start_date = models.DateField()
    end_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def total_days(self):
        return (self.end_date - self.start_date).days + 1

    @property
    def duration_display(self):
        days = self.total_days
        if days >= 365:
            months = days // 30
            return f"{months} months"
        elif days >= 30:
            months = round(days / 30, 1)
            return f"{months} months"
        else:
            return f"{days} days"

    @property
    def progress_percentage(self):
        today = timezone.now().date()
        if today < self.start_date:
            return 0
        if today > self.end_date:
            elapsed = self.total_days
        else:
            elapsed = (today - self.start_date).days + 1
        return min(100, round((elapsed / self.total_days) * 100))

    @property
    def completion_percentage(self):
        """Based on actual checkbox completions"""
        subtasks = self.subtasks.all()
        if not subtasks:
            return 0
        today = timezone.now().date()
        # Count expected completions up to today
        days_elapsed = min((today - self.start_date).days + 1, self.total_days)
        if days_elapsed <= 0:
            return 0
        expected = days_elapsed * subtasks.count()
        actual = DailyLog.objects.filter(
            subtask__main_task=self,
            date__gte=self.start_date,
            date__lte=today,
            completed=True
        ).count()
        if expected == 0:
            return 0
        return min(100, round((actual / expected) * 100))


class SubTask(models.Model):
    main_task = models.ForeignKey(MainTask, on_delete=models.CASCADE, related_name='subtasks')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.main_task.title} → {self.title}"

    def get_log_for_date(self, date):
        try:
            return self.daily_logs.get(date=date)
        except DailyLog.DoesNotExist:
            return None

    def completion_count(self):
        return self.daily_logs.filter(completed=True).count()

    def completion_percentage(self):
        total_days = self.main_task.total_days
        if total_days == 0:
            return 0
        completed = self.daily_logs.filter(completed=True).count()
        return min(100, round((completed / total_days) * 100))


class DailyLog(models.Model):
    subtask = models.ForeignKey(SubTask, on_delete=models.CASCADE, related_name='daily_logs')
    date = models.DateField()
    completed = models.BooleanField(default=False)
    note = models.CharField(max_length=200, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['subtask', 'date']
        ordering = ['date']

    def __str__(self):
        status = "✓" if self.completed else "✗"
        return f"{self.subtask.title} [{self.date}] {status}"
