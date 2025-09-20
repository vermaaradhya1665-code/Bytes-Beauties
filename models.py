from django.db import models
from django.contrib.auth.models import User
import uuid

class Subject(models.Model):
    name = models.CharField(max_length=100)
    def __str__(self):
        return self.name

class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    roll_no = models.CharField(max_length=20, unique=True)
    age = models.IntegerField(default=18)
    student_email = models.EmailField(null=True, blank=True)
    parent_email = models.EmailField(null=True, blank=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    parent_phone = models.CharField(max_length=15, null=True, blank=True)  # ✅ SMS ke liye
    subjects = models.ManyToManyField('Subject')
    photo = models.ImageField(upload_to='students/', blank=True)


    def __str__(self):
        return f"{self.user.username} ({self.roll_no})"

class AlertRecord(models.Model):
    ALERT_TYPE_CHOICES = (
        ('single', 'single_absence'),
        ('three', 'three_consecutive'),
    )
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    alert_type = models.CharField(max_length=10, choices=ALERT_TYPE_CHOICES)
    start_date = models.DateField()  # for single -> date of absence; for three -> first absent date of the 3-day window
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'subject', 'alert_type', 'start_date')

    def __str__(self):
        return f"{self.student} {self.subject} {self.alert_type} {self.start_date}"


class LowAttendanceAlert(models.Model):
    student = models.ForeignKey('Student', on_delete=models.CASCADE)
    subject = models.ForeignKey('Subject', on_delete=models.CASCADE)
    percentage = models.FloatField()
    email_sent = models.BooleanField(default=False)
    sms_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.student.user.username} - {self.subject.name} ({self.percentage:.2f}%)"


class Teacher(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    age = models.IntegerField(default=18)
    bio = models.TextField(blank=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class ClassSession(models.Model):
  teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
  subject = models.ForeignKey(Subject, on_delete=models.CASCADE)  # ✅ FK instead of CharField
  token = models.CharField (max_length=200, unique=True, default=uuid.uuid4)
  created_at = models.DateTimeField(auto_now_add=True)


def __str__(self):
    return f"{self.subject} - {self.teacher.user.username} - {self.id}"


class Attendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    session = models.ForeignKey(ClassSession, on_delete=models.CASCADE, null=True, blank=True)
    status = models.BooleanField(default=False)
    date = models.DateField(auto_now_add=True)
    timestamp = models.DateTimeField(auto_now_add=True)


class Meta:
    unique_together = ('student', 'subject', 'date','session',)
    ordering = ['-date']


def __str__(self):
    return f"{self.student} - {self.subject} - {self.date} - {self.session} - {'P' if self.status else 'A'}"
