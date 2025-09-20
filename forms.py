from django import forms
from .models import Student
from django.contrib.auth.models import User
from django import forms

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["user", "roll_no", "subjects"]  # 👈 model ke fields ka exact naam use karo

