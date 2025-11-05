import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { http, HttpResponse } from 'msw'
import { setupServer } from 'msw/node'
import { renderWithProviders } from '../test/utils'
import { FilterPanel } from './FilterPanel'
import { AlertsTable } from './AlertsTable'
import { useFilterStore } from '../lib/store'
import type { Alert } from '../types/alert'

// Mock alert data for tests
const mockAlerts: Alert[] = [
  {
    id: 'A1',
    employee: { id: 'E3', name: 'Jordan Lee', level: 3 },
    severity: 'high',
    category: 'retention',
    created_at: '2025-09-01T09:00:00Z',
    status: 'open',
  },
  {
    id: 'A2',
    employee: { id: 'E4', name: 'Casey Kim', level: 3 },
    severity: 'low',
    category: 'performance',
    created_at: '2025-09-02T10:00:00Z',
    status: 'open',
  },
  {
    id: 'A3',
    employee: { id: 'E5', name: 'Riley Chen', level: 4 },
    severity: 'medium',
    category: 'attendance',
    created_at: '2025-09-03T11:00:00Z',
    status: 'open',
  },
]

// Setup MSW server for API mocking
const server = setupServer(
  // Default handler: return all mock alerts
  http.get('http://localhost:8000/api/alerts/', ({ request }) => {
    const url = new URL(request.url)
    const severity = url.searchParams.get('severity')

    if (severity) {
      const severityList = severity.split(',')
      const filtered = mockAlerts.filter((alert) =>
        severityList.includes(alert.severity)
      )
      return HttpResponse.json(filtered)
    }

    return HttpResponse.json(mockAlerts)
  }),

  // Default dismiss handler: return dismissed alert
  http.post('http://localhost:8000/api/alerts/:id/dismiss/', ({ params }) => {
    const alert = mockAlerts.find((a) => a.id === params.id)
    if (!alert) {
      return HttpResponse.json({ detail: 'alert not found' }, { status: 404 })
    }
    return HttpResponse.json({ ...alert, status: 'dismissed' })
  })
)

// Start server before tests
beforeEach(() => {
  server.listen({ onUnhandledRequest: 'error' })
  // Reset store to default state before each test
  useFilterStore.setState({
    managerId: 'E2',
    scope: 'direct',
    severity: [],
    status: [],
    search: '',
  })
})

// Stop server after tests
afterEach(() => {
  server.resetHandlers()
  server.close()
})

describe('AlertsTable - Severity Filtering', () => {
  it('filters alerts to only show "high" severity when high severity filter is clicked', async () => {
    const user = userEvent.setup()

    // Render both FilterPanel and AlertsTable together
    renderWithProviders(
      <>
        <FilterPanel />
        <AlertsTable />
      </>
    )

    // Wait for initial alerts to load (all 3 alerts should be visible)
    await waitFor(() => {
      expect(screen.getByText('Jordan Lee')).toBeInTheDocument()
      expect(screen.getByText('Casey Kim')).toBeInTheDocument()
      expect(screen.getByText('Riley Chen')).toBeInTheDocument()
    })

    // Find and click the "high" severity filter button
    const highButton = screen.getByRole('button', { name: /^high$/i })
    await user.click(highButton)

    // Wait for filtered results - only high severity alert should remain
    await waitFor(() => {
      // High severity alert should be visible
      expect(screen.getByText('Jordan Lee')).toBeInTheDocument()
      expect(screen.getByText(/retention/i)).toBeInTheDocument()

      // Low and medium severity alerts should NOT be visible
      expect(screen.queryByText('Casey Kim')).not.toBeInTheDocument()
      expect(screen.queryByText('Riley Chen')).not.toBeInTheDocument()
    })

    // Verify the high severity badge is displayed
    expect(screen.getByText(/🚨 high/i)).toBeInTheDocument()
    expect(screen.queryByText(/😊 low/i)).not.toBeInTheDocument()
    expect(screen.queryByText(/⚠️ medium/i)).not.toBeInTheDocument()
  })
})

describe('AlertsTable - Optimistic Update Rollback', () => {
  it('rolls back optimistic update when API dismiss fails', async () => {
    const user = userEvent.setup()

    // Mock the dismiss endpoint to fail with 500 error
    server.use(
      http.post('http://localhost:8000/api/alerts/:id/dismiss/', () => {
        return HttpResponse.json(
          { detail: 'Internal server error' },
          { status: 500 }
        )
      })
    )

    // Mock alert() to prevent actual alert dialog during test
    const alertSpy = vi.spyOn(window, 'alert').mockImplementation(() => {})

    // Render the AlertsTable
    renderWithProviders(<AlertsTable />)

    // Wait for alerts to load
    await waitFor(() => {
      expect(screen.getByText('Jordan Lee')).toBeInTheDocument()
    })

    // Find the dismiss button for the first alert (Jordan Lee)
    const dismissButtons = screen.getAllByRole('button', { name: /dismiss/i })
    const firstDismissButton = dismissButtons[0]

    // Click dismiss button
    await user.click(firstDismissButton)

    // The alert should disappear briefly (optimistic update)
    // Then reappear after the API fails (rollback)
    await waitFor(() => {
      // Alert should still be visible after rollback
      expect(screen.getByText('Jordan Lee')).toBeInTheDocument()
      // Dismiss button should still be present (status is still 'open')
      expect(screen.getAllByRole('button', { name: /dismiss/i }).length).toBeGreaterThan(0)
    })

    // Verify error alert was shown
    expect(alertSpy).toHaveBeenCalledWith(
      expect.stringContaining('Failed to dismiss alert')
    )

    // Clean up
    alertSpy.mockRestore()
  })
})
