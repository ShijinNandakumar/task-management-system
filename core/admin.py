from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.db import models
from .models import CustomUser, Task


class CustomUserAdmin(UserAdmin):

    fieldsets = UserAdmin.fieldsets + (
        ("Role Information", {"fields": ("role", "assigned_admin")}),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Role Information", {"fields": ("role", "assigned_admin")}),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)

        if not request.user.is_authenticated:
            return qs.none()

        if getattr(request.user, 'role', None) == 'superadmin':
            return qs

        if getattr(request.user, 'role', None) == 'admin':
            return qs.filter(
                models.Q(assigned_admin=request.user) |
                models.Q(id=request.user.id)
            )

        return qs.none()

    def has_module_permission(self, request):
        return getattr(request.user, 'role', None) in ['superadmin', 'admin']

    def has_view_permission(self, request, obj=None):
        return getattr(request.user, 'role', None) in ['superadmin', 'admin']


class TaskAdmin(admin.ModelAdmin):

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if not request.user.is_authenticated:
            return qs.none()
        if getattr(request.user, 'role', None) == 'superadmin':
            return qs
        if getattr(request.user, 'role', None) == 'admin':
            return qs.filter(assigned_to__assigned_admin=request.user)
        return qs.none()

    def has_module_permission(self, request):
        return getattr(request.user, 'role', None) in ['superadmin', 'admin']

    def has_view_permission(self, request, obj=None):
        return getattr(request.user, 'role', None) in ['superadmin', 'admin']

    def has_add_permission(self, request):
        return getattr(request.user, 'role', None) in ['superadmin', 'admin']

    def has_change_permission(self, request, obj=None):
        return getattr(request.user, 'role', None) in ['superadmin', 'admin']

    def has_delete_permission(self, request, obj=None):
        return getattr(request.user, 'role', None) in ['superadmin', 'admin']

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "assigned_to":
            if getattr(request.user, 'role', None) == 'admin':
                kwargs["queryset"] = CustomUser.objects.filter(assigned_admin=request.user)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Task, TaskAdmin)