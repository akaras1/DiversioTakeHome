import { Handle, Position } from '@xyflow/react';
import type { Alert } from '../types/alert';

// Severity icons and colors (matching AlertsTable)
const severityIcons = {
  low: '😊',
  medium: '⚠️',
  high: '🚨',
};

const severityColors = {
  low: 'bg-blue-100 text-blue-800',
  medium: 'bg-yellow-100 text-yellow-800',
  high: 'bg-red-100 text-red-800',
};

interface EmployeeNodeData {
  name: string;
  id: string;
  level: number;
  alerts: Alert[];
  isHighlighted: boolean;
}

interface EmployeeNodeProps {
  data: EmployeeNodeData;
}

export function EmployeeNode({ data }: EmployeeNodeProps) {
  const { name, id, level, alerts, isHighlighted } = data;

  // Check if all alerts are dismissed
  const allDismissed = alerts.length > 0 && alerts.every((alert) => alert.status === 'dismissed');

  // Group and sort alerts by severity (high → medium → low)
  const severityOrder = { high: 1, medium: 2, low: 3 };
  const sortedAlerts = [...alerts].sort(
    (a, b) => severityOrder[a.severity] - severityOrder[b.severity]
  );

  // Show max 3 alerts, then "+X more"
  const displayAlerts = sortedAlerts.slice(0, 3);
  const remainingCount = sortedAlerts.length - 3;

  return (
    <div
      className={`
        relative px-4 py-3 rounded-lg shadow-md min-w-[180px]
        ${allDismissed ? '' : 'bg-white'}
        ${
          isHighlighted
            ? 'border-4 border-indigo-500 ring-2 ring-indigo-200'
            : allDismissed
            ? 'border-4 border-dashed border-red-500'
            : 'border border-gray-300 opacity-60'
        }
      `}
      style={
        allDismissed
          ? {
              background: `repeating-linear-gradient(
                45deg,
                #fee2e2 0px,
                #fee2e2 10px,
                #ef4444 10px,
                #ef4444 12px
              )`,
            }
          : undefined
      }
    >

      {/* Top handle for parent connection */}
      <Handle type="target" position={Position.Top} className="w-2 h-2" />

      {/* Employee Info */}
      <div className={`relative z-10 text-center ${isHighlighted ? 'font-bold' : ''} ${allDismissed ? 'bg-white bg-opacity-90 rounded px-2 py-1' : ''}`}>
        <div className={`text-sm font-semibold ${allDismissed ? 'line-through text-gray-700' : 'text-gray-900'} flex items-center justify-center gap-1`}>
          <span>{name}</span>
        </div>
        <div className="text-xs text-gray-600 mt-1">
          {id} • Level {level === -1 ? '?' : level}
        </div>
        {allDismissed && (
          <div className="text-xs text-red-700 font-black mt-1 uppercase tracking-wide">
            ✗ Dismissed ✗
          </div>
        )}
      </div>

      {/* Alert Badges */}
      {alerts.length > 0 && (
        <div className="mt-2 pt-2 border-t border-gray-200 space-y-1">
          {displayAlerts.map((alert, idx) => (
            <div
              key={`${alert.id}-${idx}`}
              className={`
                flex items-center justify-center
                px-2 py-0.5 text-xs rounded-full
                ${severityColors[alert.severity]}
              `}
            >
              <span className="mr-1">{severityIcons[alert.severity]}</span>
              <span className="truncate">{alert.category}</span>
            </div>
          ))}
          {remainingCount > 0 && (
            <div className="text-xs text-gray-500 text-center">
              +{remainingCount} more
            </div>
          )}
        </div>
      )}

      {/* Bottom handle for child connections */}
      <Handle type="source" position={Position.Bottom} className="w-2 h-2" />
    </div>
  );
}
