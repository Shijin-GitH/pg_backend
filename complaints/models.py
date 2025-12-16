from django.db import models
from users.models import User

class Complaint(models.Model):
    STATUS = (
        ('PENDING', 'Pending'),
        ('RESOLVED', 'Resolved'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    subject = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)