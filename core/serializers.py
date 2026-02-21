from rest_framework import serializers
from .models import Task

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'assigned_to', 'due_date', 'status', 'completion_report', 'worked_hours']
        read_only_fields = ['assigned_to', 'completion_report', 'worked_hours', 'status']

class TaskCompleteSerializer(serializers.ModelSerializer):
    completion_report = serializers.CharField(required=True)
    worked_hours = serializers.FloatField(required=True)

    class Meta:
        model = Task
        fields = ['status', 'completion_report', 'worked_hours']