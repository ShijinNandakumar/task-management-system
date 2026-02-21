# core/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .models import Task
from .serializers import TaskSerializer
from django.shortcuts import render, redirect
from .models import Task, CustomUser
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.hashers import make_password

class UserTasksView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        tasks = Task.objects.filter(assigned_to=request.user)
        serializer = TaskSerializer(tasks, many=True)
        return Response(serializer.data)


class UpdateTaskView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, id):
        try:
            # Normal users can update only their tasks
            if request.user.role == 'user':
                task = Task.objects.get(id=id, assigned_to=request.user)
            else:
                # Admin/SuperAdmin can update any task
                task = Task.objects.get(id=id)
        except Task.DoesNotExist:
            return Response({"error": "Task not found"}, status=404)

        new_status = request.data.get("status", "").lower()
        completion_report = request.data.get("completion_report")
        worked_hours = request.data.get("worked_hours")

        if new_status == "completed":
            if not completion_report or worked_hours is None:
                return Response(
                    {"error": "Completion report and worked hours are required when marking task as completed."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            try:
                worked_hours = float(worked_hours)
            except ValueError:
                return Response({"error": "Worked hours must be a number."}, status=400)
            task.completion_report = completion_report
            task.worked_hours = worked_hours

        task.status = new_status
        task.save()

        serializer = TaskSerializer(task)
        return Response(serializer.data)


class TaskReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, id):
        # Only admin or superadmin allowed
        if request.user.role not in ['admin', 'superadmin']:
            return Response(
                {"error": "You do not have permission to view this report."},
                status=403
            )

        try:
            task = Task.objects.get(id=id)
        except Task.DoesNotExist:
            return Response({"error": "Task not found"}, status=404)

        if task.status != "completed":
            return Response(
                {"error": "Report available only for completed tasks."},
                status=400
            )

        return Response({
            "task_id": task.id,
            "title": task.title,
            "completion_report": task.completion_report,
            "worked_hours": task.worked_hours
        })
    
def admin_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    error = None
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None and user.role in ['admin', 'superadmin']:
            login(request, user)
            return redirect('dashboard')
        else:
            error = "Invalid credentials or not authorized."

    return render(request, 'admin_panel/login.html', {'error': error})

@login_required
def admin_logout(request):
    logout(request)
    return redirect('admin_login')
    
@login_required
def dashboard(request):
    total_tasks = Task.objects.count()
    completed_tasks = Task.objects.filter(status='completed').count()
    total_users = CustomUser.objects.filter(role='user').count()
    return render(request, 'admin_panel/dashboard.html', {
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'total_users': total_users
    })

@login_required
def assign_task(request):
    
    if request.user.role not in ['admin', 'superadmin']:
        return redirect('dashboard')

    users = CustomUser.objects.filter(role='user') 
    tasks = Task.objects.all().order_by('-id')      

    if request.method == 'POST':
        title = request.POST['title']
        description = request.POST['description']
        assigned_to_id = request.POST['assigned_to']
        due_date = request.POST['due_date']

        assigned_user = CustomUser.objects.get(id=assigned_to_id)
        Task.objects.create(
            title=title,
            description=description,
            assigned_to=assigned_user,
            status='pending',
            due_date=due_date
        )
        return redirect('tasks')  

    return render(request, 'admin_panel/tasks.html', {'users': users, 'tasks': tasks})

@login_required
def manage_users(request):
    
    if request.user.role != 'superadmin':
        return redirect('dashboard')

    users = CustomUser.objects.exclude(id=request.user.id)  

    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = make_password(request.POST['password'])  
        role = request.POST['role']

        CustomUser.objects.create(
            username=username,
            email=email,
            password=password,
            role=role,
            is_staff=True
        )
        return redirect('users')  

    return render(request, 'admin_panel/users.html', {'users': users})

@login_required
def task_reports(request):
    
    if request.user.role not in ['admin', 'superadmin']:
        return redirect('dashboard')

    tasks = Task.objects.all().order_by('-id')
    allowed_roles = ['admin', 'superadmin']
    return render(request, 'admin_panel/task_report.html', {'tasks': tasks, 'allowed_roles': allowed_roles})