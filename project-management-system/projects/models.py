from django.db import models
from organizations.models import Organization

STATUS_CHOICES = [
    ('ACTIVE', 'Active'),
    ('COMPLETED', 'Completed'),
    ('ON_HOLD', 'On Hold'),
]

class Project(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    due_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
