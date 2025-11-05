from django.core.management.base import BaseCommand
from django.utils.dateparse import parse_datetime
from alerts.models import Employee, Alert


class Command(BaseCommand):
    help = 'Seed database with exact data from takehome.md'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding data...')

        # Clear existing data
        Alert.objects.all().delete()
        Employee.objects.all().delete()

        # Create employees with exact IDs and names from takehome.md
        employees_data = [
            {"id": "E1", "name": "Taylor Reed", "reports_to": None},
            {"id": "E2", "name": "Alex Morgan", "reports_to": "E1"},
            {"id": "E3", "name": "Jordan Lee", "reports_to": "E2"},
            {"id": "E4", "name": "Casey Kim", "reports_to": "E2"},
            {"id": "E5", "name": "Riley Chen", "reports_to": "E3"},
            {"id": "E6", "name": "Sam Patel", "reports_to": "E7"},
            {"id": "E7", "name": "Jamie Singh", "reports_to": "E8"},
            {"id": "E8", "name": "Morgan Diaz", "reports_to": "E6"},
            {"id": "E9", "name": "Avery Brooks", "reports_to": "E2"},
            {"id": "E10", "name": "Quinn Park", "reports_to": "E9"},
        ]

        # First pass: create all employees without reports_to
        for emp_data in employees_data:
            Employee.objects.create(
                id=emp_data["id"],
                name=emp_data["name"],
                reports_to=None
            )

        self.stdout.write(f'Created {len(employees_data)} employees')

        # Second pass: set reports_to relationships (including cycle)
        for emp_data in employees_data:
            if emp_data["reports_to"]:
                # Use update() to bypass validation and allow cycles
                Employee.objects.filter(id=emp_data["id"]).update(
                    reports_to_id=emp_data["reports_to"]
                )

        self.stdout.write('Set reporting relationships (including E6-E7-E8 cycle)')

        # Create alerts with exact data from takehome.md
        alerts_data = [
            {"id": "A1", "employee_id": "E3", "severity": "high", "category": "retention", "created_at": "2025-09-01T09:00:00Z", "status": "open"},
            {"id": "A2", "employee_id": "E4", "severity": "medium", "category": "engagement", "created_at": "2025-09-02T09:00:00Z", "status": "open"},
            {"id": "A3", "employee_id": "E5", "severity": "low", "category": "workload", "created_at": "2025-09-03T09:00:00Z", "status": "open"},
            {"id": "A4", "employee_id": "E5", "severity": "high", "category": "retention", "created_at": "2025-09-04T09:00:00Z", "status": "open"},
            {"id": "A5", "employee_id": "E9", "severity": "medium", "category": "engagement", "created_at": "2025-09-05T09:00:00Z", "status": "open"},
            {"id": "A6", "employee_id": "E10", "severity": "high", "category": "retention", "created_at": "2025-09-06T09:00:00Z", "status": "dismissed"},
            {"id": "A7", "employee_id": "E3", "severity": "low", "category": "workload", "created_at": "2025-09-07T09:00:00Z", "status": "open"},
            {"id": "A8", "employee_id": "E6", "severity": "medium", "category": "engagement", "created_at": "2025-09-08T09:00:00Z", "status": "open"},
            {"id": "A9", "employee_id": "E7", "severity": "high", "category": "retention", "created_at": "2025-09-09T09:00:00Z", "status": "open"},
            {"id": "A10", "employee_id": "E8", "severity": "low", "category": "workload", "created_at": "2025-09-10T09:00:00Z", "status": "open"},
            {"id": "A11", "employee_id": "E4", "severity": "high", "category": "retention", "created_at": "2025-09-11T09:00:00Z", "status": "open"},
            {"id": "A12", "employee_id": "E9", "severity": "low", "category": "workload", "created_at": "2025-09-12T09:00:00Z", "status": "open"},
            {"id": "A13", "employee_id": "E10", "severity": "medium", "category": "engagement", "created_at": "2025-09-13T09:00:00Z", "status": "open"},
            {"id": "A14", "employee_id": "E2", "severity": "low", "category": "workload", "created_at": "2025-09-14T09:00:00Z", "status": "open"},
        ]

        for alert_data in alerts_data:
            Alert.objects.create(
                id=alert_data["id"],
                employee_id=alert_data["employee_id"],
                severity=alert_data["severity"],
                category=alert_data["category"],
                created_at=parse_datetime(alert_data["created_at"]),
                status=alert_data["status"]
            )

        self.stdout.write(self.style.SUCCESS(f'Successfully seeded {len(alerts_data)} alerts'))
        self.stdout.write(self.style.SUCCESS('Database seeded successfully!'))
