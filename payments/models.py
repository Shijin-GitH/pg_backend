from django.db import models
from users.models import User
from bookings.models import Booking

class Deposit(models.Model):
    STATUS = (
        ('HELD', 'Held'),
        ('RESOLVED', 'Resolved'),
    )

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS)
    resolved_date = models.DateField(null=True, blank=True)
    remarks = models.TextField(blank=True)

class RentPayment(models.Model):
    STATUS = (
        ('PAID', 'Paid'),
        ('DUE', 'Due'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_month = models.CharField(max_length=7)
    payment_date = models.DateField(null=True, blank=True)
    payment_status = models.CharField(max_length=10, choices=STATUS)