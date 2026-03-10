# urls.py
from django.urls import path
from . import views 
from .views import ProjectListView , ProjectDetailView , ProjectCreateView , ProjectUpdateView , ProjectDeleteView , TaskListView , TaskCreateView , TaskUpdateView , TaskDeleteView, mark_task_complete, logout_view

urlpatterns = [
    path('', views.home, name='app-home'),
    path('projects/', ProjectListView.as_view(), name='app-projects'),
    path('projects/<int:pk>/', ProjectDetailView.as_view(), name='project-detail'),
    path('projects/new/', ProjectCreateView.as_view(), name='project-create'),
    path('projects/<int:pk>/update/', ProjectUpdateView.as_view(), name='project-update'),
    path('projects/<int:pk>/delete/', ProjectDeleteView.as_view(), name='project-delete'),
    path('tasks/', TaskListView.as_view(), name='app-tasks'),
    path('tasks/new/', TaskCreateView.as_view(), name='task-create'),
    path('tasks/<int:pk>/update/', TaskUpdateView.as_view(), name='task-update'),
    path('tasks/delete/<int:pk>/', TaskDeleteView.as_view(), name='task-delete'),
    path('tasks/complete/<str:task_title>/',views.mark_task_complete, name='app-mark_task_complete'),
    path('dash/', views.dash, name='app-dash'),
    path('logout/', logout_view, name='logout'),
]
