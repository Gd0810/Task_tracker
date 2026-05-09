from django.contrib import admin
from .models import MainTask, SubTask, DailyLog


class SubTaskInline(admin.TabularInline):
    model = SubTask
    extra = 1


class DailyLogInline(admin.TabularInline):
    model = DailyLog
    extra = 0


@admin.register(MainTask)
class MainTaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'start_date', 'end_date', 'total_days']
    list_filter = ['user']
    inlines = [SubTaskInline]


@admin.register(SubTask)
class SubTaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'main_task', 'order']
    inlines = [DailyLogInline]


@admin.register(DailyLog)
class DailyLogAdmin(admin.ModelAdmin):
    list_display = ['subtask', 'date', 'completed']
    list_filter = ['completed', 'date']
