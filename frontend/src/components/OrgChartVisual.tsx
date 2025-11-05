import { useMemo, useState } from 'react';
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
} from '@xyflow/react';
import type { NodeTypes } from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { useAlerts } from '../lib/api';
import { useFilterStore } from '../lib/store';
import { EmployeeNode } from './EmployeeNode';
import { createOrgChartLayout, detectHierarchies, type Hierarchy } from '../lib/orgChartLayout';

// Seed employee data with reports_to relationships
// This matches the seed data from backend
const SEED_EMPLOYEES = [
  { id: 'E1', name: 'Taylor Reed', reports_to: null, level: 1 },
  { id: 'E2', name: 'Alex Morgan', reports_to: 'E1', level: 2 },
  { id: 'E3', name: 'Jordan Lee', reports_to: 'E2', level: 3 },
  { id: 'E4', name: 'Casey Kim', reports_to: 'E2', level: 3 },
  { id: 'E5', name: 'Riley Chen', reports_to: 'E3', level: 4 },
  { id: 'E6', name: 'Sam Patel', reports_to: 'E7', level: -1 }, // Cycle
  { id: 'E7', name: 'Jamie Singh', reports_to: 'E8', level: -1 }, // Cycle
  { id: 'E8', name: 'Morgan Diaz', reports_to: 'E6', level: -1 }, // Cycle
  { id: 'E9', name: 'Avery Brooks', reports_to: 'E2', level: 3 },
  { id: 'E10', name: 'Quinn Park', reports_to: 'E9', level: 4 },
];

// Define custom node types
const nodeTypes: NodeTypes = {
  employeeNode: EmployeeNode,
};

export function OrgChartVisual() {
  const [showChart, setShowChart] = useState(true);
  const filters = useFilterStore();

  // Fetch ALL alerts (no filters) to show on org chart
  const { data: allAlerts } = useAlerts({
    managerId: filters.managerId,
    scope: 'subtree', // Always get full subtree for visualization
    severity: undefined, // No severity filter
    status: undefined, // No status filter
    search: undefined, // No search filter
  });

  // Also fetch FILTERED alerts to determine highlighting AND active hierarchy
  const { data: filteredAlerts } = useAlerts({
    managerId: filters.managerId,
    scope: filters.scope,
    severity: filters.severity.length > 0 ? filters.severity : undefined,
    status: filters.status.length > 0 ? filters.status : undefined,
    search: filters.search || undefined,
  });

  // Detect all hierarchies from seed employees
  const hierarchies = useMemo(() => detectHierarchies(SEED_EMPLOYEES), []);

  // Determine which hierarchy to show based on filtered alerts
  const activeHierarchyId = useMemo(() => {
    if (!filteredAlerts || filteredAlerts.length === 0 || hierarchies.length === 0) {
      // Default to first hierarchy (main)
      return hierarchies[0]?.id || 'main-E1';
    }

    // Get employee IDs from filtered alerts
    const visibleEmployeeIds = new Set(filteredAlerts.map((a) => a.employee.id));

    // Find first hierarchy that contains any of these employees
    for (const hierarchy of hierarchies) {
      const hasMatch = hierarchy.employeeIds.some((empId) =>
        visibleEmployeeIds.has(empId)
      );
      if (hasMatch) {
        return hierarchy.id;
      }
    }

    // Fallback to first hierarchy
    return hierarchies[0]?.id || 'main-E1';
  }, [filteredAlerts, hierarchies]);

  const activeHierarchy = hierarchies.find((h) => h.id === activeHierarchyId);

  // Filter employees to only those in active hierarchy
  const activeEmployees = useMemo(() => {
    if (!activeHierarchy) return SEED_EMPLOYEES;
    return SEED_EMPLOYEES.filter((emp) => activeHierarchy.employeeIds.includes(emp.id));
  }, [activeHierarchy]);

  // Create set of employee IDs that match current filters (for highlighting)
  const highlightedEmployeeIds = useMemo(() => {
    if (!filteredAlerts) return new Set<string>();
    return new Set(filteredAlerts.map((alert) => alert.employee.id));
  }, [filteredAlerts]);

  // Generate org chart layout for active hierarchy only
  const { nodes, edges } = useMemo(() => {
    if (!allAlerts) {
      return { nodes: [], edges: [] };
    }

    return createOrgChartLayout(
      activeEmployees,
      allAlerts,
      highlightedEmployeeIds
    );
  }, [allAlerts, activeEmployees, highlightedEmployeeIds]);

  if (!allAlerts) {
    return (
      <div className="bg-white shadow-md rounded-lg p-8 mb-6 text-center">
        <div className="text-gray-600">Loading organizational chart...</div>
      </div>
    );
  }

  return (
    <div className="bg-white shadow-md rounded-lg mb-6 overflow-hidden">
      <div className="border-b border-gray-200 px-6 py-3 bg-gray-50">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-lg font-semibold text-gray-800">
              Organizational Hierarchy
            </h3>
            <p className="text-sm text-gray-600 mt-1">
              Viewing: {activeHierarchy?.name || 'Main Organization'} • Highlighted = matches current filters
            </p>
          </div>
          <button
            onClick={() => setShowChart(!showChart)}
            className="flex items-center gap-2 px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 transition-colors"
          >
            {showChart ? (
              <>
                Hide Chart
                <svg
                  className="w-4 h-4"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M19 9l-7 7-7-7"
                  />
                </svg>
              </>
            ) : (
              <>
                Show Chart
                <svg
                  className="w-4 h-4"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M9 5l7 7-7 7"
                  />
                </svg>
              </>
            )}
          </button>
        </div>
      </div>

      {/* Hierarchy indicator and chart - only shown when expanded */}
      {showChart && (
        <>
          {/* Hierarchy indicator - non-clickable tabs showing which hierarchy is active */}
          {hierarchies.length > 1 && (
            <div className="flex gap-2 px-6 py-2 bg-gray-100 border-b border-gray-300">
              {hierarchies.map((h) => (
                <div
                  key={h.id}
                  className={`px-3 py-1.5 rounded text-sm font-medium transition-colors ${
                    h.id === activeHierarchyId
                      ? 'bg-indigo-600 text-white shadow-sm'
                      : 'bg-gray-300 text-gray-600'
                  }`}
                >
                  {h.type === 'cycle' && '⚠️ '}
                  {h.type === 'orphan' && '❓ '}
                  {h.name}
                  {h.id === activeHierarchyId && ' (Active)'}
                </div>
              ))}
            </div>
          )}

          <div style={{ height: '500px' }}>
            <ReactFlow
              nodes={nodes}
              edges={edges}
              nodeTypes={nodeTypes}
              fitView
              fitViewOptions={{ padding: 0.2 }}
              minZoom={0.5}
              maxZoom={1.5}
              defaultViewport={{ x: 0, y: 0, zoom: 0.8 }}
              nodesDraggable={false}
              nodesConnectable={false}
              elementsSelectable={false}
              proOptions={{ hideAttribution: true }}
            >
              <Background color="#e5e7eb" gap={16} />
              <Controls showInteractive={false} />
              <MiniMap
                nodeColor={(node) => {
                  return node.data.isHighlighted ? '#6366f1' : '#d1d5db';
                }}
                maskColor="rgba(0, 0, 0, 0.1)"
                position="bottom-right"
              />
            </ReactFlow>
          </div>
        </>
      )}
    </div>
  );
}
