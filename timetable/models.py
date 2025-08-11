from django.db import models
from django.contrib.auth.models import User

DAYS = [(i, d) for i, d in enumerate(['Mon','Tue','Wed','Thu','Fri','Sat'])]

class Subject(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, blank=True)
    def __str__(self):
        return self.name

class Teacher(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20, blank=True)
    subjects = models.ManyToManyField(Subject, blank=True)
    max_periods_per_day = models.PositiveIntegerField(default=6)
    availability = models.JSONField(default=dict)
    def __str__(self):
        return self.user.get_full_name() or self.user.username

class Classroom(models.Model):
    name = models.CharField(max_length=50)
    capacity = models.PositiveIntegerField(default=30)
    def __str__(self):
        return self.name

class Message(models.Model):
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    subject = models.CharField(max_length=200)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    handled = models.BooleanField(default=False)
    reason = models.CharField(max_length=50, blank=True)
    def __str__(self):
        return f"Msg from {self.teacher} @ {self.created_at}"

class TimetableSlot(models.Model):
    day = models.IntegerField(choices=DAYS)
    period = models.IntegerField()
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE)
    week = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        unique_together = ('day','period','classroom','week')
    def __str__(self):
        return f"{self.get_day_display()} P{self.period} - {self.teacher}"
