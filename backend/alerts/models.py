from django.db import models
from django.core.exceptions import ValidationError


class Employee(models.Model):
    """Employee model with self-referential reporting structure."""

    id = models.CharField(max_length=10, primary_key=True)
    name = models.CharField(max_length=100)
    reports_to = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='direct_reports'
    )

    class Meta:
        db_table = 'employees'

    def __str__(self):
        return f"{self.name} ({self.id})"

    def get_all_subordinates(self, visited=None):
        """
        Get all subordinates recursively with cycle detection.

        Uses a visited set to detect and break cycles in the reporting structure.
        Returns a set of employee IDs.
        """
        if visited is None:
            visited = set()

        if self.id in visited:  # Cycle detected
            return set()

        visited.add(self.id)
        subordinates = set()

        for direct_report in self.direct_reports.all():
            # Don't add if it's already in visited (would create cycle)
            if direct_report.id not in visited:
                subordinates.add(direct_report.id)
                # Pass a copy of visited to avoid cross-branch contamination
                subordinates.update(
                    direct_report.get_all_subordinates(visited.copy())
                )

        return subordinates

    def get_level_from_root(self):
        """
        Calculate employee's level in organizational hierarchy.

        Level 1 = CEO/root (no manager)
        Level 2 = Reports to CEO
        Level 3 = Reports to Level 2, etc.

        Returns -1 if cycle detected or max depth exceeded.
        """
        if not self.reports_to:
            return 1  # Root level (CEO)

        level = 1
        visited = set()
        current = self

        # Traverse up the reporting chain
        while current.reports_to:
            if current.id in visited:
                # Cycle detected
                return -1

            visited.add(current.id)
            current = current.reports_to
            level += 1

            # Safety check: prevent infinite loops
            if level > 100:
                return -1

        return level

    def clean(self):
        """Validate no circular reporting during save."""
        if not self.reports_to:
            return

        visited = set()
        current = self.reports_to

        while current:
            if current.id == self.id:
                raise ValidationError(
                    "Circular reporting structure detected"
                )
            if current.id in visited:
                raise ValidationError("Existing cycle in organization")

            visited.add(current.id)
            current = current.reports_to


class Alert(models.Model):
    """Alert model for employee alerts."""

    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]

    STATUS_CHOICES = [
        ('open', 'Open'),
        ('dismissed', 'Dismissed'),
    ]

    id = models.CharField(max_length=10, primary_key=True)
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name='alerts'
    )
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES)
    category = models.CharField(max_length=50)
    created_at = models.DateTimeField()
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='open'
    )

    class Meta:
        db_table = 'alerts'
        ordering = ['-created_at', 'id']  # Sort by created_at DESC, id ASC

    def __str__(self):
        return f"{self.id} - {self.employee.name} - {self.severity}"
