import { useState, useMemo } from 'react';
import { useAlerts, useDismissAlert } from '../lib/api';
import { useFilterStore } from '../lib/store';
import type { Alert, Severity } from '../types/alert';

// Severity badge colors
const severityColors = {
  low: 'bg-blue-100 text-blue-800',
  medium: 'bg-yellow-100 text-yellow-800',
  high: 'bg-red-100 text-red-800',
};

// Severity icons for visual clarity
const severityIcons = {
  low: '😊',     // Happy face - everything's okay
  medium: '⚠️',  // Warning sign - pay attention
  high: '🚨',    // Siren - urgent action needed
};

// Status badge colors
const statusColors = {
  open: 'bg-green-100 text-green-800',
  dismissed: 'bg-gray-100 text-gray-800',
};

type SortColumn = 'employee' | 'category' | 'severity' | 'status' | 'created_at';
type SortDirection = 'asc' | 'desc';

export function AlertsTable() {
  const filters = useFilterStore();
  const dismissMutation = useDismissAlert();

  // Sorting state
  const [sortColumn, setSortColumn] = useState<SortColumn>('created_at');
  const [sortDirection, setSortDirection] = useState<SortDirection>('desc');

  const { data: alerts, isLoading, error } = useAlerts({
    managerId: filters.managerId,
    scope: filters.scope,
    severity: filters.severity.length > 0 ? filters.severity : undefined,
    status: filters.status.length > 0 ? filters.status : undefined,
    search: filters.search || undefined,
  });

  // Handle column header click for sorting
  const handleSort = (column: SortColumn) => {
    if (sortColumn === column) {
      // Toggle direction if same column
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
    } else {
      // New column - default to ascending
      setSortColumn(column);
      setSortDirection('asc');
    }
  };

  // Sort alerts based on current sort column and direction
  const sortedAlerts = useMemo(() => {
    if (!alerts) return [];

    const sorted = [...alerts].sort((a, b) => {
      let aValue: any;
      let bValue: any;

      switch (sortColumn) {
        case 'employee':
          aValue = a.employee.name.toLowerCase();
          bValue = b.employee.name.toLowerCase();
          break;
        case 'category':
          aValue = a.category.toLowerCase();
          bValue = b.category.toLowerCase();
          break;
        case 'severity':
          // Sort by severity order: low < medium < high
          const severityOrder = { low: 1, medium: 2, high: 3 };
          aValue = severityOrder[a.severity as Severity];
          bValue = severityOrder[b.severity as Severity];
          break;
        case 'status':
          aValue = a.status;
          bValue = b.status;
          break;
        case 'created_at':
          aValue = new Date(a.created_at).getTime();
          bValue = new Date(b.created_at).getTime();
          break;
        default:
          return 0;
      }

      if (aValue < bValue) return sortDirection === 'asc' ? -1 : 1;
      if (aValue > bValue) return sortDirection === 'asc' ? 1 : -1;
      return 0;
    });

    return sorted;
  }, [alerts, sortColumn, sortDirection]);

  const handleDismiss = (alertId: string) => {
    dismissMutation.mutate(alertId, {
      onError: (error) => {
        console.error('Failed to dismiss alert:', error);
        alert('Failed to dismiss alert. Please try again.');
      },
    });
  };

  // Render sortable column header
  const SortableHeader = ({
    column,
    label,
  }: {
    column: SortColumn;
    label: string;
  }) => {
    const isActive = sortColumn === column;
    const arrow = isActive ? (sortDirection === 'asc' ? ' ↑' : ' ↓') : '';

    return (
      <th
        className="px-6 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider cursor-pointer hover:bg-gray-200 select-none"
        onClick={() => handleSort(column)}
      >
        <span className={isActive ? 'font-bold' : ''}>
          {label}
          {arrow}
        </span>
      </th>
    );
  };

  if (isLoading) {
    return (
      <div className="flex justify-center items-center py-12">
        <div className="text-lg text-gray-600">Loading alerts...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <div className="text-red-800 font-semibold">Error loading alerts</div>
        <div className="text-red-600 text-sm mt-1">{(error as Error).message}</div>
      </div>
    );
  }

  if (!sortedAlerts || sortedAlerts.length === 0) {
    return (
      <div className="text-center py-12">
        <div className="text-gray-500 text-lg">No alerts found</div>
        <div className="text-gray-400 text-sm mt-1">
          Try adjusting your filters
        </div>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto shadow-md rounded-lg">
      <table className="min-w-full bg-white">
        <thead className="bg-gray-100">
          <tr>
            <SortableHeader column="employee" label="Employee" />
            <SortableHeader column="category" label="Category" />
            <SortableHeader column="severity" label="Severity" />
            <SortableHeader column="status" label="Status" />
            <SortableHeader column="created_at" label="Created" />
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
              Actions
            </th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200">
          {sortedAlerts.map((alert: Alert) => (
            <tr key={alert.id} className="hover:bg-gray-50">
              <td className="px-6 py-4 whitespace-nowrap">
                <div className="text-sm font-medium text-gray-900">
                  {alert.employee.name}
                </div>
                <div className="text-sm text-gray-500">
                  {alert.employee.id} • Level {alert.employee.level === -1 ? '?' : alert.employee.level}
                </div>
              </td>
              <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700">
                {alert.category}
              </td>
              <td className="px-6 py-4 whitespace-nowrap">
                <span
                  className={`px-2 py-1 text-xs font-semibold rounded-full ${
                    severityColors[alert.severity]
                  }`}
                >
                  {severityIcons[alert.severity]} {alert.severity}
                </span>
              </td>
              <td className="px-6 py-4 whitespace-nowrap">
                <span
                  className={`px-2 py-1 text-xs font-semibold rounded-full ${
                    statusColors[alert.status]
                  }`}
                >
                  {alert.status}
                </span>
              </td>
              <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700">
                {new Date(alert.created_at).toLocaleDateString()}
              </td>
              <td className="px-6 py-4 whitespace-nowrap text-sm">
                {alert.status === 'open' && (
                  <button
                    onClick={() => handleDismiss(alert.id)}
                    disabled={dismissMutation.isPending}
                    className="text-indigo-600 hover:text-indigo-900 font-medium disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {dismissMutation.isPending ? 'Dismissing...' : 'Dismiss'}
                  </button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
