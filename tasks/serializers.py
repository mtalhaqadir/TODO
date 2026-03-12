from rest_framework import serializers
from .models import Task

#Purpose
# Serializer will:
# Convert Task → JSON
# Validate incoming API data
# Used in Create / List / Update / Delete APIs


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = "__all__"
        read_only_fields = ["id","created_at","updated_at"]