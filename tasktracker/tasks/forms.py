from django import forms
from .models import MainTask, SubTask


class MainTaskForm(forms.ModelForm):
    class Meta:
        model = MainTask
        fields = ['title', 'description', 'color', 'start_date', 'end_date']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'e.g., Gym Workout Plan'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-input',
                'rows': 3,
                'placeholder': 'Describe your task goal...'
            }),
            'color': forms.TextInput(attrs={
                'type': 'color',
                'class': 'form-color',
            }),
            'start_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-input',
            }),
            'end_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-input',
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('start_date')
        end = cleaned_data.get('end_date')
        if start and end and end <= start:
            raise forms.ValidationError("End date must be after start date.")
        return cleaned_data


class SubTaskForm(forms.ModelForm):
    class Meta:
        model = SubTask
        fields = ['title', 'description']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'e.g., Push Ups'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-input',
                'rows': 2,
                'placeholder': 'Optional description...'
            }),
        }
