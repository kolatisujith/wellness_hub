from django.db import models
from django.contrib.auth.models import User

class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=100)
    date = models.DateField()
    time = models.TimeField()
    capacity = models.IntegerField()
    seats_available = models.IntegerField(default=0)
    instructor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='events')
    image = models.ImageField(upload_to='event_images/', blank=True, null=True)

    @property
    def is_past(self):
        from django.utils import timezone
        return self.date < timezone.now().date()

    def __str__(self):
        return self.title

class Workshop(models.Model):
    CATEGORY_CHOICES = [
        ('Fitness', 'Fitness'),
        ('Mindfulness', 'Mindfulness'),
        ('Breathwork', 'Breathwork'),
        ('Posture', 'Posture'),
        ('Finance', 'Finance'),
        ('Hormonal Health', 'Hormonal Health'),
        ('Communication', 'Communication'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateField()
    time = models.TimeField()
    instructor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='workshops')
    capacity = models.IntegerField()
    seats_available = models.IntegerField()
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES)
    image = models.ImageField(upload_to='workshop_images/', blank=True, null=True)

    @property
    def is_past(self):
        from django.utils import timezone
        return self.date < timezone.now().date()

    def __str__(self):
        return self.title

class Program(models.Model):
    CATEGORY_CHOICES = [
        ('Lifestyle', 'Lifestyle'),
        ('Performance', 'Performance'),
        ('Balance', 'Balance'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    duration = models.CharField(max_length=100)  # e.g. "4 Weeks"
    instructor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='programs')
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES)
    seats_available = models.IntegerField()
    image = models.ImageField(upload_to='program_images/', blank=True, null=True)

    def __str__(self):
        return self.title

class Registration(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    booked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} → {self.event.title}"

class WorkshopRegistration(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    workshop = models.ForeignKey(Workshop, on_delete=models.CASCADE)
    booked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} → {self.workshop.title}"

class ProgramRegistration(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    program = models.ForeignKey(Program, on_delete=models.CASCADE)
    booked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} → {self.program.title}"
