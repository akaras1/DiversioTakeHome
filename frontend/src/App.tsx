import { FilterPanel } from './components/FilterPanel';
import { AlertsTable } from './components/AlertsTable';
import { OrgChartVisual } from './components/OrgChartVisual';

function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto py-8 px-4 sm:px-6 lg:px-8">
        <header className="mb-8">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">
              Manager Alerts Dashboard
            </h1>
            <p className="mt-2 text-sm text-gray-600">
              View and manage alerts for your team members
            </p>
          </div>
        </header>

        <FilterPanel />

        {/* Organizational Hierarchy Visualization */}
        <OrgChartVisual />

        <AlertsTable />
      </div>
    </div>
  );
}

export default App;
