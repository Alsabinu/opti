from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from datetime import date

from .models import Student, Broadcast, ParentMessage, MessRecord
from leave.models import LeaveRequest
from food.models import StudentDailyRecord


# ================= LOGIN =================
def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        role = request.POST.get('role')

        user = authenticate(request, username=username, password=password)

        if user is not None and user.role == role:
            login(request, user)

            if user.role == 'student':
                return redirect('student_dashboard')
            elif user.role == 'warden':
                return redirect('warden_broadcast')
            elif user.role == 'mess':
                return redirect('mess_dashboard')
            elif user.role == 'admin':
                return redirect('admin_dashboard')

        return render(request, 'login.html', {'error': 'Invalid credentials'})

    return render(request, 'login.html')


# ================= LOGOUT =================
@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


# ================= WARDEN HOME =================
@login_required
def warden_dashboard(request):
    if request.user.role != 'warden':
        return redirect('login')

    pending_count = LeaveRequest.objects.filter(status='pending').count()

    return render(request, 'warden_dashboard.html', {
        'active_page': 'dashboard',
        'pending_count': pending_count
    })


# ================= LEAVE APPLICATIONS =================
@login_required
def warden_leave(request):
    if request.user.role != 'warden':
        return redirect('login')

    if request.method == "POST":
        leave_id = request.POST.get("leave_id")
        decision = request.POST.get("decision")

        leave = LeaveRequest.objects.filter(id=leave_id).first()
        if leave:
            leave.status = decision
            leave.save()

        return redirect('warden_leave')

    pending_leaves = LeaveRequest.objects.filter(status='pending')
    processed_leaves = LeaveRequest.objects.exclude(status='pending')
    pending_count = pending_leaves.count()

    return render(request, 'warden_leave.html', {
        'pending_leaves': pending_leaves,
        'processed_leaves': processed_leaves,
        'pending_count': pending_count,
        'active_page': 'leave'
    })


# ================= BROADCASTS =================
@login_required
def warden_broadcast(request):
    if request.user.role != 'warden':
        return redirect('login')

    if request.method == "POST":
        message = request.POST.get("message")
        if message:
            Broadcast.objects.create(message=message)

        return redirect('warden_broadcast')

    broadcasts = Broadcast.objects.all().order_by('-created_at')
    pending_count = LeaveRequest.objects.filter(status='pending').count()

    return render(request, 'warden_broadcast.html', {
        'broadcasts': broadcasts,
        'active_page': 'broadcast',
        'pending_count': pending_count
    })


# ================= MARK ATTENDANCE =================
@login_required
def warden_attendance(request):
    if request.user.role != 'warden':
        return redirect('login')

    today = date.today()
    students = Student.objects.all()

    if request.method == "POST":
        student_id = request.POST.get("student_id")
        status = request.POST.get("status")

        if student_id and status:
            student = Student.objects.filter(id=student_id).first()

            if student:
                record, created = StudentDailyRecord.objects.get_or_create(
                    student=student,
                    date=today
                )

                record.present = True if status == "present" else False
                record.save()

        return redirect('warden_attendance')

    today_records = StudentDailyRecord.objects.filter(date=today)
    present_count = today_records.filter(present=True).count()
    absent_count = today_records.filter(present=False).count()
    pending_count = LeaveRequest.objects.filter(status='pending').count()

    return render(request, 'warden_attendance.html', {
        'students': students,
        'today_records': today_records,
        'present_count': present_count,
        'absent_count': absent_count,
        'today': today,
        'active_page': 'attendance',
        'pending_count': pending_count
    })


# ================= MARK MESS =================
# ================= MARK MESS =================
@login_required
def warden_mess(request):
    if request.user.role != 'warden':
        return redirect('login')

    today = date.today()
    students = Student.objects.all()
    selected_record = None
    selected_student_id = None

    # ✅ Handle POST (Save)
    if request.method == "POST":
        student_id = request.POST.get("student_id")

        breakfast = request.POST.get("breakfast")
        lunch = request.POST.get("lunch")
        dinner = request.POST.get("dinner")

        if student_id:
            student = Student.objects.filter(id=student_id).first()

            if student:
                record, created = StudentDailyRecord.objects.get_or_create(
                    student=student,
                    date=today
                )

                record.breakfast = True if breakfast == "yes" else False
                record.lunch = True if lunch == "yes" else False
                record.dinner = True if dinner == "yes" else False

                record.save()

        return redirect(f"{request.path}?student_id={student_id}")

    # ✅ Handle GET (Load)
    selected_student_id = request.GET.get("student_id")

    if selected_student_id:
        student = Student.objects.filter(id=selected_student_id).first()
        if student:
            selected_record = StudentDailyRecord.objects.filter(
                student=student,
                date=today
            ).first()

    pending_count = LeaveRequest.objects.filter(status='pending').count()

    return render(request, 'warden_mess.html', {
        'students': students,
        'active_page': 'mess',
        'pending_count': pending_count,
        'today': today,
        'selected_record': selected_record,
        'selected_student_id': selected_student_id
    })


# ================= PARENT MESSAGES =================
@login_required
def warden_parent(request):
    if request.user.role != 'warden':
        return redirect('login')

    students = Student.objects.all()
    today_records = StudentDailyRecord.objects.filter(date=date.today())

    if request.method == "POST":
        student_id = request.POST.get("student_id")
        message = request.POST.get("parent_message_text")

        student = Student.objects.filter(id=student_id).first()
        if student:
            ParentMessage.objects.create(
                student=student,
                message=message
            )

        return redirect('warden_parent')

    pending_count = LeaveRequest.objects.filter(status='pending').count()

    return render(request, 'warden_parent.html', {
        'students': students,
        'today_records': today_records,
        'active_page': 'parent',
        'pending_count': pending_count
    })


# ================= STUDENT ATTENDANCE =================
@login_required
def student_attendance(request):
    if request.user.role != 'warden':
        return redirect('login')

    today = date.today()
    students = Student.objects.all()

    if request.method == "POST":
        student_id = request.POST.get("student_id")
        status = request.POST.get("status")

        student = Student.objects.filter(id=student_id).first()
        if student:
            record, created = StudentDailyRecord.objects.get_or_create(
                student=student,
                date=today
            )
            record.present = True if status == "present" else False
            record.save()

        return redirect('student_attendance')

    today_records = StudentDailyRecord.objects.filter(date=today)
    present_count = today_records.filter(present=True).count()
    absent_count = today_records.filter(present=False).count()

    return render(request, 'student_attendance.html', {
        'students': students,
        'today_records': today_records,
        'present_count': present_count,
        'absent_count': absent_count,
        'today': today
    })


# ================= STUDENT DASHBOARD =================
@login_required
def student_dashboard(request):
    if request.user.role != 'student':
        return redirect('login')
    return render(request, 'student_dashboard.html')


# ================= MESS DASHBOARD =================
@login_required
def mess_dashboard(request):
    if request.user.role != 'mess':
        return redirect('login')
    return render(request, 'mess_dashboard.html')


# ================= ADMIN DASHBOARD =================
@login_required
def admin_dashboard(request):
    if request.user.role != 'admin':
        return redirect('login')
    return render(request, 'admin_dashboard.html')