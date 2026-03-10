# views.py
from urllib.parse import unquote
from django.http import HttpResponse
from .models import Project, Task
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView , DetailView , CreateView , UpdateView , DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin , UserPassesTestMixin
from django.urls import reverse_lazy
from itertools import chain
from django.db.models.functions import Coalesce
from django.utils import timezone
from datetime import datetime
from .forms import ProjectForm , TaskForm
from django.contrib.auth import logout

def home(request):
    return render(request, 'core/home.html')

def logout_view(request):
    logout(request)
    response = redirect('login')  
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    return response

@login_required
def projects(request):
    context = {
        'projects': Project.objects.all()
    }
    return render(request, 'core/projects.html', context)

class ProjectListView(ListView):
    model = Project
    template_name = 'core/projects.html'
    context_object_name = 'projects'
    ordering = ['-datecreated']

    def get_queryset(self):
        # Filter projects by the logged-in user
        return Project.objects.filter(author=self.request.user)


class ProjectDetailView(DetailView):
    model = Project
    template_name = 'core/projects_detail.html'
    

class ProjectCreateView(LoginRequiredMixin,CreateView):
    model = Project
    form_class = ProjectForm  # Use the custom form class
    template_name = 'core/project_form.html'  # Specify the template to use

    def form_valid(self , form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class ProjectUpdateView(LoginRequiredMixin,UserPassesTestMixin,UpdateView):
    model = Project
    fields = ['title', 'description' , 'status']
    def form_valid(self , form):
        form.instance.author = self.request.user
        return super().form_valid(form)
    def test_func(self):
        project = self.get_object()
        if self.request.user == project.author :
            return True
        return False

class ProjectDeleteView(DeleteView,LoginRequiredMixin,UserPassesTestMixin):
    model = Project
    success_url = '/projects/'
    def test_func(self):
        project = self.get_object()
        if self.request.user == project.author :
            return True
        return False
        


class TaskListView(LoginRequiredMixin, ListView):
    model = Task
    template_name = 'core/tasks.html'  # Path to your template
    context_object_name = 'tasks'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Filter tasks by the logged-in user (i.e., the author of the task)
        user_tasks = Task.objects.filter(author=self.request.user)
        
        # Categorize the tasks by their status, all filtered by the logged-in user
        context['recent_tasks'] = user_tasks.order_by('-createdate')  # Sorted by creation date
        context['in_progress_tasks'] = user_tasks.filter(status='In Progress')
        context['completed_tasks'] = user_tasks.filter(status='Completed')

        return context


class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    fields = ['title', 'status']  # Add fields based on your model
    template_name = 'core/task_form.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

class TaskUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Task
    fields = ['title', 'status']  # Add fields based on your model
    template_name = 'core/task_form.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def test_func(self):
        task = self.get_object()
        return self.request.user == task.author

class TaskDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Task
    success_url = reverse_lazy('app-tasks')  # Redirect to the task list page after deletion

    # Override the get method to delete the task directly
    def get(self, request, *args, **kwargs):
        self.object = self.get_object()  # Retrieve the task to be deleted
        return self.delete(request, *args, **kwargs)  # Call delete directly

    # Override the delete method to perform the deletion and redirect
    def delete(self, request, *args, **kwargs):
        response = super().delete(request, *args, **kwargs)  # Call the parent delete method
        return redirect(self.success_url)  # Redirect to the task list view

    # Specify the test function to determine if the user has permission to delete the task
    def test_func(self):
        task = self.get_object()
        return self.request.user == task.author  # Ensure the user is the owner of the task


def mark_task_complete(request, task_title):
    # Decode the task title in case it was URL-encoded
    task_title = unquote(task_title)
    task = get_object_or_404(Task, title=task_title)
    
    # Toggle the status between 'In Progress' and 'Completed'
    if task.status == 'In Progress':
        task.status = 'Completed'
    else:
        task.status = 'In Progress'
    
    task.save()
    return redirect('app-tasks')  # Redirect to the tasks view after updating

@login_required
def dash(request):
    projects = Project.objects.filter(author=request.user).values('id', 'title', 'datecreated', 'description', 'status')
    tasks = Task.objects.filter(author=request.user).values('id', 'title', 'createdate', 'status')

    totalproject = Project.objects.all().count()
    completedprojects = Project.objects.filter(status='Completed').count()

    alltask = Task.objects.all().count()
    completetasks = Task.objects.filter(status='Completed').count()

    # Calculate project progress percentage
    project_progress = (completedprojects / totalproject * 100) if totalproject > 0 else 0

    # Calculate task progress percentage
    task_progress = (completetasks / alltask * 100) if alltask > 0 else 0

    # Recent activities (combine projects and tasks)
    recent_activities = []

    for project in projects:
        recent_activities.append({
            'id': project['id'],
            'title': project['title'],
            'description': project['description'],
            'activity_date': project['datecreated'],
            'activity_type': 'project',
            'status': project['status']
        })

    for task in tasks:
        recent_activities.append({
            'id': task['id'],
            'title': task['title'],
            'activity_date': task['createdate'],
            'activity_type': 'task',
            'status': task['status']
        })

    # Sort by activity_date (descending order)
    recent_activities.sort(key=lambda x: x['activity_date'].date() if isinstance(x['activity_date'], datetime) else x['activity_date'], reverse=True)

    context = {
        'recent_activities': recent_activities,
        'totalpro': totalproject,
        'completedpro': completedprojects,
        'project_progress': project_progress,  # Percentage progress for projects
        'totaltask': alltask,
        'completedtask': completetasks,
        'task_progress': task_progress,  # Percentage progress for tasks
    }

    return render(request, 'core/dash.html', context)
@login_required
def dash(request):
    # Filter projects and tasks by the logged-in user
    projects = Project.objects.filter(author=request.user).values('id', 'title', 'datecreated', 'description', 'status')
    tasks = Task.objects.filter(author=request.user).values('id', 'title', 'createdate', 'status')

    # Calculate total number of projects for the logged-in user
    totalproject = projects.count()

    # Calculate the number of completed projects for the logged-in user
    completedprojects = projects.filter(status='Completed').count()

    # Calculate total number of tasks for the logged-in user
    alltask = tasks.count()

    # Calculate the number of completed tasks for the logged-in user
    completetasks = tasks.filter(status='Completed').count()

    # Calculate project progress percentage (only if there are projects)
    project_progress = (completedprojects / totalproject * 100) if totalproject > 0 else 0

    # Calculate task progress percentage (only if there are tasks)
    task_progress = (completetasks / alltask * 100) if alltask > 0 else 0

    # Combine projects and tasks into a list of recent activities
    recent_activities = []

    for project in projects:
        recent_activities.append({
            'id': project['id'],
            'title': project['title'],
            'description': project['description'],
            'activity_date': project['datecreated'],
            'activity_type': 'project',
            'status': project['status']
        })

    for task in tasks:
        recent_activities.append({
            'id': task['id'],
            'title': task['title'],
            'activity_date': task['createdate'],
            'activity_type': 'task',
            'status': task['status']
        })

    # Sort activities by date (most recent first)
    recent_activities.sort(key=lambda x: x['activity_date'].date() if isinstance(x['activity_date'], datetime) else x['activity_date'], reverse=True)

    # Pass the data to the template
    context = {
        'recent_activities': recent_activities,
        'totalpro': totalproject,
        'completedpro': completedprojects,
        'project_progress': project_progress,  # Percentage progress for projects
        'totaltask': alltask,
        'completedtask': completetasks,
        'task_progress': task_progress,  # Percentage progress for tasks
    }

    return render(request, 'core/dash.html', context)
