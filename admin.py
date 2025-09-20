from django.contrib import admin
from .models import Student, Subject, Attendance
from .models import LowAttendanceAlert
from .models import Teacher, Student, ClassSession, Attendance



admin.site.register(Teacher)

admin.site.register(ClassSession)

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('user', 'roll_no', 'student_email', 'parent_email')  # ✅ दोनों emails दिखेंगे
    list_filter = ('subjects',)
    search_fields = ('user__username', 'roll_no', 'student_email', 'parent_email')
    filter_horizontal = ('subjects',)

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name",)

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("student", "subject", "status", "date")
    list_filter = ("subject", "status", "date")

    # attendance_app/admin.py


@admin.register(LowAttendanceAlert)
class LowAttendanceAlertAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'percentage', 'email_sent', 'sms_sent', 'created_at')
    list_filter = ('email_sent', 'sms_sent', 'subject')
    ordering = ('-created_at',)

