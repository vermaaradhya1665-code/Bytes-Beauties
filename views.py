# attendance_app/views.py
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io, base64, openpyxl, csv
from io import BytesIO
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import logout, authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.conf import settings
from  django.contrib.auth import authenticate, login
from .forms import StudentForm
from .models import ClassSession, Student, Teacher, Attendance, Subject
from .utils import make_qr_token, load_qr_token, check_and_notify
import qrcode
import ipaddress
from django.core import signing
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.urls import reverse
import qrcode, io, base64, uuid
from django.shortcuts import render, get_object_or_404
from .models import Subject, ClassSession, Teacher
from django.conf import settings
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.urls import reverse
import qrcode, io, base64
from .models import Teacher, ClassSession, Subject
import uuid
import uuid, io, base64, qrcode
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.http import HttpResponse
from .models import Teacher, ClassSession
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Teacher, Subject, Student, Attendance
import matplotlib.pyplot as plt
from io import BytesIO
import base64
from django.utils.timezone import now
from django.utils import timezone

# ---------------- Home ----------------
def home(request):
    return render(request, 'attendance_app/home.html')

def logout_view(request):
    logout(request)
    return redirect('home')

# ---------------- Student CRUD ----------------
def add_student(request):
    subjects = Subject.objects.all()
    if request.method == 'POST':
        username = request.POST['username']
        first_name = request.POST['first_name']
        last_name = request.POST['last_name']
        password = request.POST['password']

        roll_no = request.POST['roll_no']
        student_email = request.POST.get('student_email')
        parent_email = request.POST.get('parent_email')
        selected_subjects = request.POST.getlist('subjects')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists!")
            return redirect('add_student')

        user = User.objects.create_user(
            username=username, password=password,
            first_name=first_name, last_name=last_name
        )
        student = Student.objects.create(
            user=user, roll_no=roll_no,
            student_email=student_email, parent_email=parent_email
        )
        student.subjects.set(selected_subjects)
        student.save()
        messages.success(request, "Student added successfully!")
        return redirect('teacher_dashboard')

    return render(request, 'attendance_app/add_student.html', {'subjects': subjects})

def update_student(request, id):
    student = get_object_or_404(Student, id=id)
    subjects = Subject.objects.all()
    if request.method == 'POST':
        student.user.username = request.POST['username']
        student.user.first_name = request.POST['first_name']
        student.user.last_name = request.POST['last_name']
        student.roll_no = request.POST['roll_no']
        student.student_email = request.POST.get('student_email')
        student.parent_email = request.POST.get('parent_email')
        student.user.save()
        student.subjects.set(request.POST.getlist('subjects'))
        student.save()
        messages.success(request, 'Student updated successfully!')
        return redirect('teacher_dashboard')

    return render(request, 'attendance_app/update_student.html',
                  {'student': student, 'subjects': subjects})

def delete_student(request, id):
    student = get_object_or_404(Student, id=id)
    student.user.delete()
    messages.success(request, 'Student deleted successfully!')
    return redirect('teacher_dashboard')

# ---------------- Attendance ----------------
@login_required
def mark_attendance(request):
    students = Student.objects.all()
    subjects = Subject.objects.all()
    if request.method == 'POST':
        subject_id = request.POST.get('subject')
        if not subject_id:
            messages.error(request, "Please select a subject")
            return redirect('mark_attendance')

        subject = Subject.objects.get(id=subject_id)
        for student in students:
            status = request.POST.get(f'status_{student.id}', 'off') == 'on'
            Attendance.objects.create(student=student, subject=subject, status=status)
            check_and_notify(student, subject)   # ✅ notification call

        messages.success(request, 'Attendance marked successfully!')
        return redirect('teacher_dashboard')

    return render(request, 'attendance_app/mark_attendance.html', {'students': students, 'subjects': subjects})


@login_required
def teacher_dashboard(request):
    # Get the teacher object for logged-in user
    teacher = get_object_or_404(Teacher, user=request.user)

    # Subjects taught by this teacher
    subjects = Subject.objects.filter(classsession__teacher=teacher).distinct()

    # Students enrolled in these subjects
    students = Student.objects.filter(subjects__in=subjects).distinct()

    data = []

    for student in students:
        sub_data = []
        alerts = []

        # Only subjects this student has which teacher also teaches
        student_subjects = student.subjects.filter(id__in=subjects)

        for subject in student_subjects:
            attendance = Attendance.objects.filter(student=student, subject=subject)
            total = attendance.count()
            present = attendance.filter(status=True).count()
            percentage = round((present / total) * 100, 2) if total > 0 else 0

            sub_data.append({"subject": subject.name, "percentage": percentage})

            if percentage < 75:
                alerts.append(f"{subject.name}: {percentage}%")

        # Generate attendance graph
        if sub_data:
            fig, ax = plt.subplots(figsize=(6, 4))
            labels = [s["subject"] for s in sub_data]
            percentages = [s["percentage"] for s in sub_data]
            ax.barh(labels, percentages, color="lightgreen")
            ax.set_xlim(0, 100)
            ax.set_xlabel("Attendance %")
            ax.set_title(f"{student.user.username} Attendance")
            for i, v in enumerate(percentages):
                ax.text(v + 1, i, f"{v}%", va="center")
            buf = BytesIO()
            plt.tight_layout()
            plt.savefig(buf, format="png")
            buf.seek(0)
            graph = base64.b64encode(buf.getvalue()).decode("utf-8")
            plt.close(fig)
        else:
            graph = None

        data.append({
            "student": student,
            "subjects": sub_data,
            "graph": graph,
            "alerts": alerts
        })

    return render(request, "attendance_app/teacher_dashboard.html", {
        "teacher": teacher,
        "data": data
    })


@login_required
def teacher_start_session_qr(request, session_id):
    session = get_object_or_404(ClassSession, id=session_id)
    try:
        teacher = Teacher.objects.get(user=request.user)
    except Teacher.DoesNotExist:
        messages.error(request, 'Only teachers can start sessions')
        return redirect('home')

    if session.teacher != teacher:
        messages.error(request, 'You do not own this session')
        return redirect('teacher_dashboard')

    token = make_qr_token(session.id)
    url = request.build_absolute_uri(f"/attend/validate/?token={token}")

    img = qrcode.make(url)
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    return HttpResponse(buffer.getvalue(), content_type='image/png')

def _get_client_ip(request):
    xff = request.META.get('HTTP_X_FORWARDED_FOR')
    if xff:
        return xff.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')

def ip_in_campus(cidr_list, ip_str):
    try:
        ip = ipaddress.ip_address(ip_str)
    except Exception:
        return False
    for cidr in cidr_list:
        try:
            if ip in ipaddress.ip_network(cidr):
                return True
        except Exception:
            continue
    return False

#--------------------------
@login_required(login_url='/student/login/')
def validate_attendance(request):
    token = request.GET.get('token')
    if not token:
        messages.error(request, 'Invalid QR token')
        return redirect('home')

    # Session token validate karo
    try:
        session = ClassSession.objects.get(token=token)
    except ClassSession.DoesNotExist:
        messages.error(request, 'Invalid QR token')
        return redirect('home')

    # ✅ Student check
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, 'Only students can mark attendance')
        return redirect('home')

    # ✅ Attendance mark
    att, created = Attendance.objects.get_or_create(
        session=session,
        student=student,
        subject=session.subject,
        date=timezone.now().date() # agar model me hai
    )
    if created:
        att.status = True
        att.save()
        messages.success(request, 'Attendance marked successfully')
    else:
        messages.info(request, 'Attendance already recorded')

    return redirect('student_dashboard')

# ---------------- Student Dashboard ----------------
@login_required
def student_dashboard(request):
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        student = None

    if not student:
        return render(request, "attendance_app/home.html", {"error": "Student not found!"})

    attendance_list = Attendance.objects.filter(student=student).order_by('-timestamp')

    subjects = Subject.objects.all()
    sub_data, labels, percentages = [], [], []

    for sub in subjects:
        total = Attendance.objects.filter(student=student, subject=sub).count()
        present = Attendance.objects.filter(student=student, subject=sub, status=True).count()
        percentage = (present / total * 100) if total else 0
        sub_data.append({'subject': sub.name, 'percentage': round(percentage, 2)})
        labels.append(sub.name)
        percentages.append(percentage)

    # 📊 Attendance Graph
    plt.figure(figsize=(5, 4))
    plt.bar(labels, percentages, color='skyblue')
    plt.ylim(0, 100)
    plt.title(f"{student.user.username}'s Attendance")
    plt.xticks(rotation=45, ha='right')

    buf = io.BytesIO()
    plt.tight_layout()
    plt.savefig(buf, format='png')
    buf.seek(0)
    graph_uri = base64.b64encode(buf.read()).decode('utf-8')
    plt.close()

    # ⚠️ Low attendance alerts (<75%)
    low_alerts = [sub for sub in sub_data if sub['percentage'] < 75]

    return render(request, "attendance_app/student_dashboard.html", {
        "student": student,
        "attendance_list": attendance_list,
        "sub_data": sub_data,
        "graph": graph_uri,
        "low_alerts": low_alerts,
    })

# Excel Report
@login_required
def export_excel(request):
    students = Student.objects.all()
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = "Attendance"
    sheet.append(['Roll No', 'Name', 'Subject', 'Attendance %'])

    for student in students:
        subjects = student.subjects.all()
        for sub in subjects:
            total = Attendance.objects.filter(student=student, subject=sub).count()
            present = Attendance.objects.filter(student=student, subject=sub, status=True).count()
            percentage = (present / total * 100) if total else 0
            sheet.append([student.roll_no, student.user.username, sub.name, round(percentage, 2)])

    output = io.BytesIO()
    workbook.save(output)
    output.seek(0)

    response = HttpResponse(
        output,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'inline; filename=attendance.xlsx'
    return response

# Add Subject
@login_required
def add_subject(request):
    if request.method == 'POST':
        name = request.POST['name']
        if not name:
            messages.error(request, "Subject name is required")
        elif Subject.objects.filter(name=name).exists():
            messages.error(request, "Subject already exists")
        else:
            Subject.objects.create(name=name)
            messages.success(request, "Subject added successfully!")
            return redirect('teacher_dashboard')
    return render(request, 'attendance_app/add_subject.html')

# Create Student (using form)
@login_required
def create_student(request):
    if request.method == "POST":
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Student created successfully!")
            return redirect("teacher_dashboard")
    else:
        form = StudentForm()
    return render(request, "attendance_app/create_student.html", {"form": form})

# Student Login
def student_login(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None and not user.is_staff:
            login(request, user)
            return redirect('student_dashboard')
        else:
            message = "Invalid credentials or staff user cannot login here."
            return render(request, 'attendance_app/student_login.html', {'message': message})
    return render(request, 'attendance_app/student_login.html')

# Import students from uploaded CSV (POST with file field "csv_file")
@login_required
def import_students_from_csv(request):
    if request.method == "POST":
        csv_file = request.FILES.get("csv_file")

        if not csv_file or not csv_file.name.endswith(".csv"):
            messages.error(request, "⚠ Please upload a CSV file only.")
            return redirect("import_students_from_csv")

        decoded_file = csv_file.read().decode("utf-8").splitlines()
        reader = csv.DictReader(decoded_file)

        for row in reader:
            username = row.get("username", "").strip()
            first_name = row.get("first_name", "").strip()
            last_name = row.get("last_name", "").strip()
            roll_no = row.get("roll_no", "").strip()
            student_email = row.get("student_email", "").strip()
            parent_email = row.get("parent_email", "").strip()
            parent_phone = row.get("parent_phone", "").strip()
            subjects = row.get("subjects", "")

            if not username:
                messages.warning(request, f"⚠ Skipped row, username missing: {row}")
                continue

            user, created = User.objects.get_or_create(
                username=username,
                defaults={"first_name": first_name, "last_name": last_name, "email": student_email}
            )
            if created:
                user.set_password("default123")
                user.save()

            student, created = Student.objects.get_or_create(
                user=user,
                defaults={
                    "roll_no": roll_no,
                    "student_email": student_email,
                    "parent_email": parent_email,
                    "parent_phone": parent_phone,
                }
            )
            if not created:
                # Update roll_no and emails if student exists
                student.roll_no = roll_no
                student.student_email = student_email
                student.parent_email = parent_email
                student.parent_phone = parent_phone
                student.save()

            # Add subjects
            for subj in subjects.split(";"):
                subj = subj.strip()
                if subj:
                    subject_obj, _ = Subject.objects.get_or_create(name=subj)
                    student.subjects.add(subject_obj)

        messages.success(request, "✅ Students imported successfully!")
        return redirect("teacher_dashboard")

    return render(request, "attendance_app/import_students.html")



def user_login(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            if user.is_staff:   # Teacher/Admin
                return redirect("teacher_dashboard")
            else:               # Student
                return redirect("student_dashboard")
        else:
            messages.error(request, "Invalid username or password")
            return redirect("login")

    return render(request, "attendance_app/login.html")

@login_required
def generate_qr(request):
    teacher = get_object_or_404(Teacher, user=request.user)

    # Subject teacher ke liye ClassSession ke through pick karo
    last_session = ClassSession.objects.filter(teacher=teacher).last()
    subject = last_session.subject if last_session else None

    if not subject:
        messages.error(request, "No subject assigned to this teacher.")
        return redirect("teacher_dashboard")

    token = str(uuid.uuid4())
    session = ClassSession.objects.create(teacher=teacher, subject=subject, token=token)

    ip = "192.168.9.238"
    validate_url = reverse("validate_attendance")
    url = f"http://{ip}:8000{validate_url}?token={token}"

    qr = qrcode.make(url)
    buffer = io.BytesIO()
    qr.save(buffer, format="PNG")
    img_str = base64.b64encode(buffer.getvalue()).decode()

    return render(request, "attendance_app/show_qr.html", {
        "qr_code": img_str,
        "qr_url": url,
        "subject": subject
    })
