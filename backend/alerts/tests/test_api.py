import pytest
from rest_framework.test import APIClient
from alerts.models import Employee, Alert
from django.utils.dateparse import parse_datetime


@pytest.mark.django_db
class TestAlertsAPI:
    """Tests for the Alerts API filtering and validation."""

    def setup_method(self):
        """Set up test data."""
        self.client = APIClient()

        # Create manager hierarchy: E1 -> E2 -> E3
        self.e1 = Employee.objects.create(id="E1", name="CEO", reports_to=None)
        self.e2 = Employee.objects.create(id="E2", name="Manager", reports_to=self.e1)
        self.e3 = Employee.objects.create(id="E3", name="Employee", reports_to=self.e2)

        # Create alerts
        Alert.objects.create(
            id="A1", employee=self.e2, severity="high", category="retention",
            created_at=parse_datetime("2025-09-01T09:00:00Z"), status="open"
        )
        Alert.objects.create(
            id="A2", employee=self.e3, severity="medium", category="engagement",
            created_at=parse_datetime("2025-09-02T09:00:00Z"), status="open"
        )

    def test_manager_id_required(self):
        """Test that manager_id parameter is required."""
        response = self.client.get('/api/alerts/')
        assert response.status_code == 400
        assert response.data['detail'] == 'manager_id is required'

    def test_manager_not_found(self):
        """Test 404 when manager doesn't exist."""
        response = self.client.get('/api/alerts/', {'manager_id': 'NONEXISTENT'})
        assert response.status_code == 404
        assert response.data['detail'] == 'manager not found'

    def test_invalid_scope(self):
        """Test 400 for invalid scope value."""
        response = self.client.get('/api/alerts/', {
            'manager_id': 'E1',
            'scope': 'invalid'
        })
        assert response.status_code == 400
        assert response.data['detail'] == 'invalid scope'

    def test_invalid_severity(self):
        """Test 400 for invalid severity values."""
        response = self.client.get('/api/alerts/', {
            'manager_id': 'E1',
            'severity': 'critical,super_high'  # invalid values
        })
        assert response.status_code == 400
        assert response.data['detail'] == 'invalid severity'

    def test_invalid_status(self):
        """Test 400 for invalid status values."""
        response = self.client.get('/api/alerts/', {
            'manager_id': 'E1',
            'status': 'pending,archived'  # invalid values
        })
        assert response.status_code == 400
        assert response.data['detail'] == 'invalid status'

    def test_direct_scope_default(self):
        """Test that scope defaults to 'direct' when not specified."""
        # E1 has direct report E2 (not E3)
        response = self.client.get('/api/alerts/', {'manager_id': 'E1'})
        assert response.status_code == 200
        # Should only get A1 (for E2), not A2 (for E3)
        assert len(response.data) == 1
        assert response.data[0]['id'] == 'A1'

    def test_subtree_scope(self):
        """Test subtree scope includes all subordinates."""
        # E1 subtree includes E2 and E3
        response = self.client.get('/api/alerts/', {
            'manager_id': 'E1',
            'scope': 'subtree'
        })
        assert response.status_code == 200
        # Should get both A1 and A2
        assert len(response.data) == 2

    def test_severity_filter_single(self):
        """Test filtering by single severity value."""
        response = self.client.get('/api/alerts/', {
            'manager_id': 'E1',
            'scope': 'subtree',
            'severity': 'high'
        })
        assert response.status_code == 200
        assert len(response.data) == 1
        assert response.data[0]['severity'] == 'high'

    def test_severity_filter_multiple(self):
        """Test filtering by comma-separated severity values."""
        response = self.client.get('/api/alerts/', {
            'manager_id': 'E1',
            'scope': 'subtree',
            'severity': 'high,medium'
        })
        assert response.status_code == 200
        assert len(response.data) == 2

    def test_status_filter(self):
        """Test filtering by status."""
        # Dismiss one alert
        self.client.post('/api/alerts/A1/dismiss/')

        # Filter for only open
        response = self.client.get('/api/alerts/', {
            'manager_id': 'E1',
            'scope': 'subtree',
            'status': 'open'
        })
        assert response.status_code == 200
        assert len(response.data) == 1
        assert response.data[0]['status'] == 'open'

    def test_name_search_case_insensitive(self):
        """Test case-insensitive employee name search."""
        response = self.client.get('/api/alerts/', {
            'manager_id': 'E1',
            'scope': 'subtree',
            'q': 'manager'  # Should match "Manager" (E2)
        })
        assert response.status_code == 200
        assert len(response.data) == 1
        assert response.data[0]['employee']['name'] == 'Manager'

    def test_sorting_created_at_desc(self):
        """Test that results are sorted by created_at DESC, id ASC."""
        # Create more alerts with different timestamps
        Alert.objects.create(
            id="A3", employee=self.e2, severity="low", category="workload",
            created_at=parse_datetime("2025-09-03T09:00:00Z"), status="open"
        )

        response = self.client.get('/api/alerts/', {
            'manager_id': 'E1',
            'scope': 'subtree'
        })
        assert response.status_code == 200

        # Should be sorted by created_at DESC
        dates = [item['created_at'] for item in response.data]
        assert dates == sorted(dates, reverse=True)

    def test_response_schema(self):
        """Test that response matches the exact schema from requirements."""
        response = self.client.get('/api/alerts/', {
            'manager_id': 'E1',
            'scope': 'direct'
        })
        assert response.status_code == 200

        alert = response.data[0]
        # Check all required fields
        assert 'id' in alert
        assert 'employee' in alert
        assert 'severity' in alert
        assert 'category' in alert
        assert 'created_at' in alert
        assert 'status' in alert

        # Check nested employee structure
        assert 'id' in alert['employee']
        assert 'name' in alert['employee']
        assert len(alert['employee']) == 2  # Only id and name
