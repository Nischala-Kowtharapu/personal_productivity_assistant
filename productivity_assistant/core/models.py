from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from django.urls import reverse

class Project(models.Model):
    title = models.CharField(max_length=100)
    description=models.TextField(max_length=300)
    datecreated = models.DateTimeField(default=timezone.now)
    duedate = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=30, choices=[('In Progress', 'In Progress'), ('Completed', 'Completed')])
    author=models.ForeignKey(User,on_delete = models.CASCADE)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('project-detail' , kwargs = {'pk':self.pk})


class Task(models.Model):
    title = models.CharField(max_length=60)
    createdate = models.DateField(default=timezone.now)
    status = models.CharField(max_length=30, choices=[('In Progress', 'In Progress'), ('Completed', 'Completed')])
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('app-tasks' )