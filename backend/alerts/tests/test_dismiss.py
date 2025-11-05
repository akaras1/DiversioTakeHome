import pytest
from rest_framework.test import APIClient
from alerts.models import Employee, Alert
from django.utils.dateparse import parse_datetime


@pytest.mark.django_db
class TestDismissIdempotency:
    """Tests for dismiss action idempotency requirement."""

    def setup_method(self):
        """Set up test data before each test."""
        self.client = APIClient()

        # Create test employee
        self.employee = Employee.objects.create(
            id="E1",
            name="Test Employee",
            reports_to=None
        )

        # Create test alert
        self.alert = Alert.objects.create(
            id="A1",
            employee=self.employee,
            severity="high",
            category="retention",
            created_at=parse_datetime("2025-09-01T09:00:00Z"),
            status="open"
        )

    def test_dismiss_is_idempotent(self):
        """
        Test that dismissing the same alert twice works correctly.
        Critical requirement from takehome.md: "Idempotent — dismissing
        an already-dismissed alert returns 200 with the unchanged resource."
        """
        # First dismiss - should change status to dismissed
        response = self.client.post(f'/api/alerts/{self.alert.id}/dismiss/')
        assert response.status_code == 200
        assert response.data['status'] == 'dismissed'

        # Second dismiss - should still return 200 with dismissed status
        response = self.client.post(f'/api/alerts/{self.alert.id}/dismiss/')
        assert response.status_code == 200
        assert response.data['status'] == 'dismissed'

        # Verify in database that it's still dismissed
        self.alert.refresh_from_db()
        assert self.alert.status == 'dismissed'

    def test_dismiss_nonexistent_alert(self):
        """Test that dismissing a non-existent alert returns 404."""
        response = self.client.post('/api/alerts/NONEXISTENT/dismiss/')
        assert response.status_code == 404
        assert response.data['detail'] == 'alert not found'

    def test_dismiss_returns_correct_shape(self):
        """Test that dismiss returns the correct response schema."""
        response = self.client.post(f'/api/alerts/{self.alert.id}/dismiss/')

        assert response.status_code == 200
        # Verify response has all required fields
        assert 'id' in response.data
        assert 'employee' in response.data
        assert 'severity' in response.data
        assert 'category' in response.data
        assert 'created_at' in response.data
        assert 'status' in response.data

        # Verify nested employee structure
        assert 'id' in response.data['employee']
        assert 'name' in response.data['employee']

    def test_multiple_dismisses_same_alert(self):
        """Test multiple dismisses of the same alert all return 200."""
        for i in range(5):
            response = self.client.post(f'/api/alerts/{self.alert.id}/dismiss/')
            assert response.status_code == 200, f"Dismiss #{i+1} failed"
            assert response.data['status'] == 'dismissed'


@pytest.mark.django_db
class TestDismissIntegration:
    """Integration tests for dismiss with filtering."""

    def setup_method(self):
        """Set up test data."""
        self.client = APIClient()

        # Create manager with direct report
        self.manager = Employee.objects.create(id="E1", name="Manager", reports_to=None)
        self.employee = Employee.objects.create(id="E2", name="Employee", reports_to=self.manager)

        # Create open alert
        self.alert = Alert.objects.create(
            id="A1",
            employee=self.employee,
            severity="high",
            category="retention",
            created_at=parse_datetime("2025-09-01T09:00:00Z"),
            status="open"
        )

    def test_dismissed_alert_not_in_open_filter(self):
        """Test that dismissed alerts don't show up when filtering status=open."""
        # Initially alert should appear in open status
        response = self.client.get('/api/alerts/', {
            'manager_id': 'E1',
            'status': 'open'
        })
        assert response.status_code == 200
        assert len(response.data) == 1

        # Dismiss the alert
        self.client.post(f'/api/alerts/{self.alert.id}/dismiss/')

        # Now it shouldn't appear in open filter
        response = self.client.get('/api/alerts/', {
            'manager_id': 'E1',
            'status': 'open'
        })
        assert response.status_code == 200
        assert len(response.data) == 0

    def test_dismissed_alert_in_dismissed_filter(self):
        """Test that dismissed alerts show up when filtering status=dismissed."""
        # Dismiss the alert
        self.client.post(f'/api/alerts/{self.alert.id}/dismiss/')

        # Should appear in dismissed filter
        response = self.client.get('/api/alerts/', {
            'manager_id': 'E1',
            'status': 'dismissed'
        })
        assert response.status_code == 200
        assert len(response.data) == 1
        assert response.data[0]['status'] == 'dismissed'

    def test_dismissed_alert_in_default_filter(self):
        """Test that dismissed alerts show up by default (no status filter)."""
        # Dismiss the alert
        self.client.post(f'/api/alerts/{self.alert.id}/dismiss/')

        # Should still appear when no status filter (default = all)
        response = self.client.get('/api/alerts/', {
            'manager_id': 'E1'
        })
        assert response.status_code == 200
        assert len(response.data) == 1
        assert response.data[0]['status'] == 'dismissed'
