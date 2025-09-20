from django.apps import AppConfig

class AttendanceAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'attendance_app'

    def ready(self):   # 👈 dhyaan do: ye class ke andar hai
        from . import signals
