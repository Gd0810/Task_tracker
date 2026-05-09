from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('analytics/', views.analytics, name='analytics'),

    # Main tasks
    path('task/create/', views.create_task, name='create_task'),
    path('task/<int:pk>/', views.task_detail, name='task_detail'),
    path('task/<int:pk>/edit/', views.edit_task, name='edit_task'),
    path('task/<int:pk>/delete/', views.delete_task, name='delete_task'),
    path('task/<int:pk>/day/<str:date_str>/', views.day_detail, name='day_detail'),

    # Subtasks
    path('task/<int:pk>/subtask/add/', views.add_subtask, name='add_subtask'),
    path('subtask/<int:pk>/delete/', views.delete_subtask, name='delete_subtask'),

    # AJAX
    path('api/toggle-log/', views.toggle_log, name='toggle_log'),
]
