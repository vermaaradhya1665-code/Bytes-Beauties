from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
   path('', views.home, name='home'),
   path("generate_qr/", views.generate_qr, name="generate_qr"),
    path("teacher_dashboard/", views.teacher_dashboard, name="teacher_dashboard"),
    path("student_dashboard/", views.student_dashboard, name="student_dashboard"),
    path('logout/', views.logout_view, name='logout'),# <- ye add karo
    path("logout/", auth_views.LogoutView.as_view(next_page="home"), name="logout"),
    path('student/add/', views.add_student, name='add_student'),
    path('student/update/<int:id>/', views.update_student, name='update_student'),
    path('student/delete/<int:id>/', views.delete_student, name='delete_student'),
    path('attendance/mark/', views.mark_attendance, name='mark_attendance'),
    path('export/', views.export_excel, name='export_excel'),
    path('subject/add/', views.add_subject, name='add_subject'),
    path("create-student/", views.create_student, name="create_student"),
    path('student/login/', views.student_login, name='student_login'),
    path("attend/validate/", views.validate_attendance, name="validate_attendance"),
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('teacher/dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    path('import-csv/', views.import_students_from_csv, name='import_students'),
    path("import-csv/", views.import_students_from_csv, name="import_students_from_csv"),
    path('student/', views.student_dashboard, name='student_dashboard'),
    path('teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path(
    "student/login/",
    auth_views.LoginView.as_view(template_name="attendance_app/login.html"),
    name="student_login"
    ),

    path('teacher/session/<int:session_id>/qr/', views.teacher_start_session_qr, name='teacher_qr'),
    path('attend/validate/', views.validate_attendance, name='validate_attendance'),
    path("validate_attendance/", views.validate_attendance, name="validate_attendance"),

]
