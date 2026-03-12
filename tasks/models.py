# Create your models here.
from django.db import models


class Task(models.Model):
    STATUS_CHOICE = [
        ("pending", "Pending"),
        ("completed","Completed"),
    ]
    
    title = models.CharField(max_length=255)
    description = models.CharField(blank=True,null=True)
    status = models.CharField(max_length=20,choices=STATUS_CHOICE,default="pending")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title