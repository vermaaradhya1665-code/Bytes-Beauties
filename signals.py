from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Attendance
from .utils import check_and_notify


@receiver(post_save, sender=Attendance)
def send_absent_alert(sender, instance, created, **kwargs):
    """
    Attendance save/update hone ke baad call hota hai
    """
    if not instance.status:  # agar absent hai
        check_and_notify(instance.student, instance.subject)