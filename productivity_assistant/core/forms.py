from django import forms
from .models import Project, Task

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['title', 'description', 'duedate', 'status']  # Include all relevant project fields
        widgets = {
            'duedate': forms.DateInput(attrs={'type': 'date'})  # Use HTML5 date input
        }
class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'status']  # Include necessary task fields
