import { useFilterStore } from '../lib/store';
import type { Severity, Status } from '../types/alert';

const severities: Severity[] = ['low', 'medium', 'high'];
const statuses: Status[] = ['open', 'dismissed'];

export function FilterPanel() {
  const {
    managerId,
    scope,
    severity,
    status,
    search,
    setManagerId,
    toggleScope,
    toggleSeverity,
    setStatus,
    setSearch,
  } = useFilterStore();

  return (
    <div className="bg-white shadow-md rounded-lg p-6 mb-6">
      <h2 className="text-xl font-bold text-gray-800 mb-4">Filters</h2>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Manager ID Input */}
        <div>
          <label
            htmlFor="managerId"
            className="block text-sm font-medium text-gray-700 mb-1"
          >
            Manager ID
          </label>
          <input
            id="managerId"
            type="text"
            value={managerId}
            onChange={(e) => setManagerId(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
            placeholder="E2"
          />
        </div>

        {/* Scope Toggle */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Scope
          </label>
          <button
            onClick={toggleScope}
            className={`w-full px-4 py-2 rounded-md font-medium transition-colors ${
              scope === 'direct'
                ? 'bg-indigo-600 text-white hover:bg-indigo-700'
                : 'bg-purple-600 text-white hover:bg-purple-700'
            }`}
          >
            {scope === 'direct' ? 'Direct Reports' : 'Full Subtree'}
          </button>
        </div>

        {/* Search Input */}
        <div>
          <label
            htmlFor="search"
            className="block text-sm font-medium text-gray-700 mb-1"
          >
            Search Employee Name
          </label>
          <input
            id="search"
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
            placeholder="Employee name..."
          />
        </div>

        {/* Severity Filters */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Severity
          </label>
          <div className="flex flex-wrap gap-2">
            {severities.map((sev) => (
              <button
                key={sev}
                onClick={() => toggleSeverity(sev)}
                className={`px-3 py-1 text-sm font-medium rounded-full transition-colors ${
                  severity.includes(sev)
                    ? 'bg-indigo-600 text-white'
                    : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                }`}
              >
                {sev}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Status Filters */}
      <div className="mt-4">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Status
        </label>
        <div className="flex gap-2">
          <button
            onClick={() => setStatus([])}
            className={`px-4 py-2 text-sm font-medium rounded-md transition-colors ${
              status.length === 0
                ? 'bg-indigo-600 text-white'
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            All
          </button>
          {statuses.map((stat) => (
            <button
              key={stat}
              onClick={() => setStatus([stat])}
              className={`px-4 py-2 text-sm font-medium rounded-md transition-colors ${
                status.length === 1 && status.includes(stat)
                  ? 'bg-indigo-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              {stat}
            </button>
          ))}
        </div>
      </div>

      {/* Active Filters Display */}
      {(severity.length > 0 || status.length > 0 || search) && (
        <div className="mt-4 pt-4 border-t border-gray-200">
          <div className="text-sm text-gray-600">
            Active filters:{' '}
            {severity.length > 0 && (
              <span className="font-medium">
                Severity: {severity.join(', ')}
              </span>
            )}
            {severity.length > 0 && (status.length > 0 || search) && ' | '}
            {status.length > 0 && (
              <span className="font-medium">Status: {status.join(', ')}</span>
            )}
            {status.length > 0 && search && ' | '}
            {search && (
              <span className="font-medium">Search: "{search}"</span>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
