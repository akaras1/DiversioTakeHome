from rest_framework import serializers
from .models import Employee, Alert


class EmployeeSerializer(serializers.ModelSerializer):
    """Serializer for Employee model - used nested in Alert responses."""

    level = serializers.SerializerMethodField()

    class Meta:
        model = Employee
        fields = ['id', 'name', 'level']

    def get_level(self, obj):
        """Calculate and return employee's organizational level."""
        return obj.get_level_from_root()


class AlertSerializer(serializers.ModelSerializer):
    """
    Serializer for Alert model with nested employee data.

    Matches the exact response schema required:
    {
        "id": "A1",
        "employee": { "id": "E3", "name": "Jordan Lee", "level": 3 },
        "severity": "high",
        "category": "retention",
        "created_at": "2025-09-01T09:00:00Z",
        "status": "open"
    }
    """

    employee = EmployeeSerializer(read_only=True)

    class Meta:
        model = Alert
        fields = ['id', 'employee', 'severity', 'category', 'created_at', 'status']
