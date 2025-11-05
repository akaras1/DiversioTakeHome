import pytest
from rest_framework.test import APIClient
from alerts.models import Employee, Alert
from django.utils.dateparse import parse_datetime


@pytest.mark.django_db
class TestEmployeeLevel:
    """Tests for employee organizational level calculation."""

    def test_root_employee_is_level_1(self):
        """CEO/root employee with no manager should be Level 1."""
        e1 = Employee.objects.create(id="E1", name="CEO", reports_to=None)
        assert e1.get_level_from_root() == 1

    def test_direct_report_is_level_2(self):
        """Direct report to CEO should be Level 2."""
        e1 = Employee.objects.create(id="E1", name="CEO", reports_to=None)
        e2 = Employee.objects.create(id="E2", name="Manager", reports_to=e1)
        assert e2.get_level_from_root() == 2

    def test_multi_level_hierarchy(self):
        """Test proper level calculation across multiple levels."""
        # Create hierarchy: E1 -> E2 -> E3 -> E5
        e1 = Employee.objects.create(id="E1", name="CEO", reports_to=None)
        e2 = Employee.objects.create(id="E2", name="VP", reports_to=e1)
        e3 = Employee.objects.create(id="E3", name="Manager", reports_to=e2)
        e5 = Employee.objects.create(id="E5", name="Employee", reports_to=e3)

        assert e1.get_level_from_root() == 1
        assert e2.get_level_from_root() == 2
        assert e3.get_level_from_root() == 3
        assert e5.get_level_from_root() == 4

    def test_cycle_returns_negative_one(self):
        """Employees in a cycle should return level -1."""
        # Create cycle: E6 -> E7 -> E8 -> E6
        e6 = Employee.objects.create(id="E6", name="A", reports_to=None)
        e7 = Employee.objects.create(id="E7", name="B", reports_to=None)
        e8 = Employee.objects.create(id="E8", name="C", reports_to=None)

        # Set up cycle using update to bypass validation
        Employee.objects.filter(id="E6").update(reports_to_id="E7")
        Employee.objects.filter(id="E7").update(reports_to_id="E8")
        Employee.objects.filter(id="E8").update(reports_to_id="E6")

        # Reload from database
        e6.refresh_from_db()
        e7.refresh_from_db()
        e8.refresh_from_db()

        assert e6.get_level_from_root() == -1
        assert e7.get_level_from_root() == -1
        assert e8.get_level_from_root() == -1

    def test_level_included_in_api_response(self):
        """Test that level field is included in API alert responses."""
        client = APIClient()

        # Create hierarchy: E1 -> E2 -> E3
        e1 = Employee.objects.create(id="E1", name="CEO", reports_to=None)
        e2 = Employee.objects.create(id="E2", name="Manager", reports_to=e1)
        e3 = Employee.objects.create(id="E3", name="Employee", reports_to=e2)

        # Create alert for E3
        Alert.objects.create(
            id="A1",
            employee=e3,
            severity="high",
            category="retention",
            created_at=parse_datetime("2025-09-01T09:00:00Z"),
            status="open"
        )

        # Fetch alerts for E2's direct reports
        response = client.get('/api/alerts/', {'manager_id': 'E2'})

        assert response.status_code == 200
        assert len(response.data) == 1

        # Check that level is included and correct
        alert = response.data[0]
        assert 'employee' in alert
        assert 'level' in alert['employee']
        assert alert['employee']['level'] == 3  # E3 is Level 3

    def test_mixed_levels_in_response(self):
        """Test that different employees show correct levels in API response."""
        client = APIClient()

        # Create hierarchy with multiple branches
        e1 = Employee.objects.create(id="E1", name="CEO", reports_to=None)
        e2 = Employee.objects.create(id="E2", name="VP", reports_to=e1)
        e3 = Employee.objects.create(id="E3", name="Manager A", reports_to=e2)
        e4 = Employee.objects.create(id="E4", name="Manager B", reports_to=e2)
        e5 = Employee.objects.create(id="E5", name="Employee", reports_to=e3)

        # Create alerts for different levels
        Alert.objects.create(
            id="A1", employee=e3, severity="high", category="retention",
            created_at=parse_datetime("2025-09-01T09:00:00Z"), status="open"
        )
        Alert.objects.create(
            id="A2", employee=e4, severity="medium", category="engagement",
            created_at=parse_datetime("2025-09-02T09:00:00Z"), status="open"
        )
        Alert.objects.create(
            id="A3", employee=e5, severity="low", category="workload",
            created_at=parse_datetime("2025-09-03T09:00:00Z"), status="open"
        )

        # Fetch all alerts in E2's subtree
        response = client.get('/api/alerts/', {
            'manager_id': 'E2',
            'scope': 'subtree'
        })

        assert response.status_code == 200
        assert len(response.data) == 3

        # Verify each employee has correct level
        employee_levels = {
            alert['employee']['id']: alert['employee']['level']
            for alert in response.data
        }

        assert employee_levels['E3'] == 3  # Manager A
        assert employee_levels['E4'] == 3  # Manager B
        assert employee_levels['E5'] == 4  # Employee under Manager A
