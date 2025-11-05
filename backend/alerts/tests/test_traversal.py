import pytest
from alerts.models import Employee, Alert
from django.utils.dateparse import parse_datetime


@pytest.mark.django_db
class TestSubtreeTraversal:
    """Tests for organizational hierarchy traversal with cycle detection."""

    def test_direct_reports_no_cycle(self):
        """Test getting direct reports works correctly."""
        # Create simple hierarchy: E1 -> E2, E3
        e1 = Employee.objects.create(id="E1", name="Manager", reports_to=None)
        e2 = Employee.objects.create(id="E2", name="Report 1", reports_to=e1)
        e3 = Employee.objects.create(id="E3", name="Report 2", reports_to=e1)

        # E1 should have 2 direct reports
        direct_reports = list(e1.direct_reports.all())
        assert len(direct_reports) == 2
        assert set(dr.id for dr in direct_reports) == {"E2", "E3"}

    def test_subtree_without_cycle(self):
        """Test subtree traversal works correctly without cycles."""
        # Create hierarchy: E1 -> E2 -> E3
        e1 = Employee.objects.create(id="E1", name="CEO", reports_to=None)
        e2 = Employee.objects.create(id="E2", name="Manager", reports_to=e1)
        e3 = Employee.objects.create(id="E3", name="Employee", reports_to=e2)

        # E1's subtree should include E2 and E3
        subordinates = e1.get_all_subordinates()
        assert subordinates == {"E2", "E3"}

        # E2's subtree should include only E3
        subordinates = e2.get_all_subordinates()
        assert subordinates == {"E3"}

    def test_subtree_with_cycle_detection(self):
        """
        Test that cycle in org chart doesn't crash subtree query.
        This is the critical test from takehome.md requirements.
        """
        # Create cycle: E6 -> E7 -> E8 -> E6 (from seed data)
        e6 = Employee.objects.create(id="E6", name="Sam Patel", reports_to=None)
        e7 = Employee.objects.create(id="E7", name="Jamie Singh", reports_to=None)
        e8 = Employee.objects.create(id="E8", name="Morgan Diaz", reports_to=None)

        # Set up the cycle (bypassing validation)
        e7.reports_to = e8
        e7.save()
        e8.reports_to = e6
        e8.save()
        e6.reports_to = e7
        e6.save()

        # Should handle gracefully and not infinite loop
        subordinates = e7.get_all_subordinates()

        # Should detect cycle and return limited set
        assert len(subordinates) < 100, "Detected infinite loop - subordinates count too high"
        # Expected: E6 and E8 (E7 is the starting point)
        assert subordinates == {"E6", "E8"}

    def test_subtree_with_seeded_cycle(self):
        """
        Test using the exact cycle from seed data: E6->E7, E7->E8, E8->E6.
        Expected behavior for E7 subtree: should return E6, E8.
        """
        # Create employees
        e6 = Employee.objects.create(id="E6", name="Sam Patel", reports_to=None)
        e7 = Employee.objects.create(id="E7", name="Jamie Singh", reports_to=None)
        e8 = Employee.objects.create(id="E8", name="Morgan Diaz", reports_to=None)

        # Set up cycle as in seed data
        e6.reports_to = e7
        e6.save()
        e7.reports_to = e8
        e7.save()
        e8.reports_to = e6
        e8.save()

        # Test E7's subtree
        subordinates_e7 = e7.get_all_subordinates()
        assert subordinates_e7 == {"E6", "E8"}, f"Expected {{E6, E8}}, got {subordinates_e7}"

    def test_complex_hierarchy_with_multiple_branches(self):
        """Test complex hierarchy matching takehome.md E2 example."""
        # Create hierarchy:
        # E1 (CEO)
        #   E2 (Manager)
        #     E3 (Employee)
        #       E5 (Employee)
        #     E4 (Employee)
        #     E9 (Employee)
        #       E10 (Employee)

        e1 = Employee.objects.create(id="E1", name="Taylor Reed", reports_to=None)
        e2 = Employee.objects.create(id="E2", name="Alex Morgan", reports_to=e1)
        e3 = Employee.objects.create(id="E3", name="Jordan Lee", reports_to=e2)
        e4 = Employee.objects.create(id="E4", name="Casey Kim", reports_to=e2)
        e5 = Employee.objects.create(id="E5", name="Riley Chen", reports_to=e3)
        e9 = Employee.objects.create(id="E9", name="Avery Brooks", reports_to=e2)
        e10 = Employee.objects.create(id="E10", name="Quinn Park", reports_to=e9)

        # E2's direct reports: E3, E4, E9
        direct = list(e2.direct_reports.values_list('id', flat=True))
        assert set(direct) == {"E3", "E4", "E9"}

        # E2's subtree: E3, E4, E5, E9, E10
        subtree = e2.get_all_subordinates()
        assert subtree == {"E3", "E4", "E5", "E9", "E10"}
