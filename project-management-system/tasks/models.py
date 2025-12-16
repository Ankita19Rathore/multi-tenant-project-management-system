from django.db import models

# Create your models here.
from django.db import models
from projects.models import Project

TASK_STATUS_CHOICES = [
    ('TODO', 'Todo'),
    ('IN_PROGRESS', 'In Progress'),
    ('DONE', 'Done'),
]

class Task(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=TASK_STATUS_CHOICES)
    assignee_email = models.EmailField(blank=True)
    due_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
