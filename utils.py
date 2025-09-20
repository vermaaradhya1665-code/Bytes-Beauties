# attendance_app/utils.py
from django.core.mail import send_mail
from django.conf import settings
from datetime import timedelta, date
from .models import Attendance, Student, Subject



from django.core import signing

SALT = 'attendence-app-salt-v1'  # change per deployment/semester

def make_qr_token(session_id):
    data = {'session_id': int(session_id)}
    token = signing.dumps(data, salt=SALT)
    return token

def load_qr_token(token, max_age_seconds=120):
    # raises signing.SignatureExpired or signing.BadSignature if invalid
    data = signing.loads(token, salt=SALT, max_age=max_age_seconds)
    return data

def check_and_notify(student, subject):
    """
    ✅ Send alert if:
    1. Student is absent today for this subject.
    2. Student is absent consecutively 3 days for this subject.
    """

    # 1️⃣ Check if student is absent today
    today = date.today()
    today_attendance = Attendance.objects.filter(student=student, subject=subject, date=today).first()

    if today_attendance and not today_attendance.status:  # absent today
        subject_email = f"Absent Alert for {subject.name}"
        message_email = f"Dear {student.user.first_name},\n\nYou were marked absent today for {subject.name}."
        send_email(student.student_email, subject_email, message_email)
        send_email(student.parent_email, subject_email, f"Your child {student.user.first_name} was absent today for {subject.name}.")

    # 2️⃣ Check consecutive 3 days absence
    last_three_days = [today - timedelta(days=i) for i in range(3)]
    absent_count = Attendance.objects.filter(student=student, subject=subject, date__in=last_three_days, status=False).count()

    if absent_count == 3:
        subject_email = f"⚠ 3 Consecutive Absences for {subject.name}"
        message_email = f"Dear {student.user.first_name},\n\nYou have been absent for {subject.name} for the last 3 consecutive days."
        send_email(student.student_email, subject_email, message_email)
        send_email(student.parent_email, subject_email, f"Your child {student.user.first_name} has been absent for {subject.name} for the last 3 consecutive days.")


def send_email(to_email, subject, message):
    """
    Send email using Django settings.
    """
    if not to_email:  # अगर email blank है तो skip कर दो
        return
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [to_email],
        fail_silently=False,
    )

