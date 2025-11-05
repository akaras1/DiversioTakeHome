from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from .models import Employee, Alert
from .serializers import AlertSerializer


class AlertViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Alert model with comprehensive filtering.

    Endpoints:
    - GET /api/alerts?manager_id=<id>&scope=direct|subtree[&severity=high,medium&q=alex&status=open,dismissed]
    - POST /api/alerts/{id}/dismiss
    """

    serializer_class = AlertSerializer

    def get_queryset(self):
        """
        Filter alerts based on manager's scope (direct or subtree).

        Query Parameters:
        - manager_id (required): ID of the manager
        - scope (optional): 'direct' or 'subtree', defaults to 'direct'
        - severity (optional): comma-separated list (low, medium, high)
        - status (optional): comma-separated list (open, dismissed), defaults to all
        - q (optional): case-insensitive search on employee name

        Returns:
        - Alerts for employees in the manager's scope, sorted by created_at DESC, id ASC
        """
        # Get manager_id (required)
        manager_id = self.request.query_params.get('manager_id')
        if not manager_id:
            return Alert.objects.none()

        # Validate manager exists
        try:
            manager = Employee.objects.get(id=manager_id)
        except Employee.DoesNotExist:
            return Alert.objects.none()

        # Get scope (default: 'direct')
        scope = self.request.query_params.get('scope', 'direct')

        # Validate scope
        if scope not in ['direct', 'subtree']:
            return Alert.objects.none()

        # Get employee IDs based on scope
        if scope == 'direct':
            # Only direct reports
            employee_ids = list(
                manager.direct_reports.values_list('id', flat=True)
            )
        else:  # subtree
            # All subordinates (with cycle detection)
            employee_ids = list(manager.get_all_subordinates())

        # Start with alerts for these employees
        queryset = Alert.objects.filter(employee_id__in=employee_ids)

        # Apply severity filter (comma-separated)
        severity_param = self.request.query_params.get('severity')
        if severity_param:
            severities = [s.strip() for s in severity_param.split(',')]
            # Validate severities
            valid_severities = {'low', 'medium', 'high'}
            if not all(s in valid_severities for s in severities):
                return Alert.objects.none()
            queryset = queryset.filter(severity__in=severities)

        # Apply status filter (comma-separated)
        status_param = self.request.query_params.get('status')
        if status_param:
            statuses = [s.strip() for s in status_param.split(',')]
            # Validate statuses
            valid_statuses = {'open', 'dismissed'}
            if not all(s in valid_statuses for s in statuses):
                return Alert.objects.none()
            queryset = queryset.filter(status__in=statuses)

        # Apply name search (case-insensitive substring)
        q = self.request.query_params.get('q')
        if q:
            queryset = queryset.filter(employee__name__icontains=q)

        # Prefetch employee data to avoid N+1 queries
        queryset = queryset.select_related('employee')

        return queryset

    def list(self, request, *args, **kwargs):
        """
        Override list to add proper error handling.

        Returns:
        - 404 if manager_id not found
        - 400 if invalid scope, severity, or status values
        """
        # Validate required manager_id
        manager_id = request.query_params.get('manager_id')
        if not manager_id:
            return Response(
                {"detail": "manager_id is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate manager exists
        try:
            Employee.objects.get(id=manager_id)
        except Employee.DoesNotExist:
            return Response(
                {"detail": "manager not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Validate scope
        scope = request.query_params.get('scope', 'direct')
        if scope not in ['direct', 'subtree']:
            return Response(
                {"detail": "invalid scope"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate severity
        severity_param = request.query_params.get('severity')
        if severity_param:
            severities = [s.strip() for s in severity_param.split(',')]
            valid_severities = {'low', 'medium', 'high'}
            if not all(s in valid_severities for s in severities):
                return Response(
                    {"detail": "invalid severity"},
                    status=status.HTTP_400_BAD_REQUEST
                )

        # Validate status
        status_param = request.query_params.get('status')
        if status_param:
            statuses = [s.strip() for s in status_param.split(',')]
            valid_statuses = {'open', 'dismissed'}
            if not all(s in valid_statuses for s in statuses):
                return Response(
                    {"detail": "invalid status"},
                    status=status.HTTP_400_BAD_REQUEST
                )

        # All validations passed, proceed with normal list
        return super().list(request, *args, **kwargs)

    @action(detail=True, methods=['post'])
    def dismiss(self, request, pk=None):
        """
        Dismiss an alert (set status to 'dismissed').

        Idempotent: dismissing an already-dismissed alert returns 200.

        Returns:
        - 200 with updated alert
        - 404 if alert not found
        """
        try:
            alert = Alert.objects.get(pk=pk)
        except Alert.DoesNotExist:
            return Response(
                {"detail": "alert not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Set status to dismissed (idempotent - works even if already dismissed)
        alert.status = 'dismissed'
        alert.save()

        serializer = self.get_serializer(alert)
        return Response(serializer.data, status=status.HTTP_200_OK)
