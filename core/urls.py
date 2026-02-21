from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import UserTasksView
from .views import UpdateTaskView
from .views import TaskReportView
from .views import dashboard, assign_task, manage_users, task_reports, admin_login, admin_logout


urlpatterns = [
    path('login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('tasks/', UserTasksView.as_view(), name='user_tasks'),
    path('tasks/<int:id>/', UpdateTaskView.as_view(), name='task-complete'),  
    path('tasks/<int:id>/report/', TaskReportView.as_view(), name='task_report'),
    path('admin_panel/dashboard/', dashboard, name='dashboard'),
    path('admin_panel/tasks/', assign_task, name='tasks'),          # <-- matches navbar
    path('admin_panel/users/', manage_users, name='users'),
    path('admin_panel/task_reports/', task_reports, name='task_reports'),    
    path('admin_panel/login/', admin_login, name='admin_login'),
    path('admin_panel/logout/', admin_logout, name='admin_logout'),
]   