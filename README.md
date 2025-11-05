# Manager Alerts Dashboard

Django REST + React/TypeScript take-home assignment for managing employee alerts with organizational hierarchy support.

## Setup & Run

### Backend (3 commands)
```bash
cd backend
pip install -r requirements.txt
python manage.py migrate && python manage.py seed_data
python manage.py runserver  # http://localhost:8000
```

### Frontend (2 commands)
```bash
cd frontend
npm install
npm run dev  # http://localhost:5173
```

### Run Tests

**Backend (pytest) 
```bash
cd backend && pytest alerts/tests/ -v
# 25 tests pass, including required:
# - test_subtree_with_cycle_detection (cycle prevention)
# - test_dismiss_is_idempotent (idempotency)
```

**Frontend (Vitest) 
```bash
cd frontend && npm test
# 2 tests pass, including required:
# - filters alerts to only show "high" severity (MSW mocking)
# - rolls back optimistic update when API dismiss fails
```

---

## Time Spent & What I Cut

**Total Time:** ~2 hours (including AI assistance)

**Breakdown:**
- Research on Django, pytest, Vitest: 40 min - **unfamiliar stack**
- Backend setup & API: 30 min
- Frontend components & state: 45 min
- Visual hierarchy chart (React Flow): 30 min - **most complex part**
- Debugging cycle detection & tests: 15 min

**What I Cut for Time:**
- URL query persistence (nuqs) - Would add 15 min
- Pagination - Would add 20 min
- Better error handling/toasts - Would add 10 min

**Where Time Went:**
- Research on **pytest** (I'm mostly Next.js/Vitest focused recently per resume)
- Research on **Django test setup** (unfamiliar with pytest fixtures)
- React Flow integration + debugging cycle detection bugs
- Getting hierarchy auto-switching working correctly

---

## How I Used AI/LLMs

**AI Used:** Claude Code for ~70% of code generation

**Where AI Helped:**
- Boilerplate (Django models, DRF serializers, React components)
- Initial pytest test structure
- React Flow setup research

**Where AI Had Limitations:**
- **Multiple bugs** in cycle detection algorithm (had to manually fix DFS return logic)
- Incorrect React Flow TypeScript imports (had to research docs)
- Tailwind CSS v4 breaking changes (had to debug and downgrade to v3)
- pytest configuration issues (had to manually configure)


---

## Self-Review

### Why This Solution is Good 
1. **Visual Org Chart** - Interactive React Flow chart with automatic hierarchy detection (main tree vs circular groups) and context-aware switching based on filters
2. **Robust Cycle Handling** - Fixed critical DFS bug to correctly detect ALL cycle nodes (E6, E7, E8), not just some
3. **Enhanced UX** - Sortable columns, severity icons, employee levels, dramatic dismissed-alert styling with CSS gradients
4. **Comprehensive Tests** - 25 backend pytest tests + 2 frontend Vitest tests (MSW mocking) covering cycle detection, idempotency, filtering, and optimistic updates

### What I'd Improve Next
1. **Better Errors** - Replace alert() with toast notifications (react-hot-toast)
2. **Performance** - Add pagination for large datasets, currently fetches all alerts
3. **User Alert History** - Timeline view showing all past alerts per employee with status changes and resolution tracking
4. **Analytics Dashboard** - Metrics with ratios showing alerts per quarter/year, breakdown by category and severity, trend analysis
5. **Predictive Analytics** - ML-based probability scoring for future alerts per employee based on historical patterns (requires minimum 6 months of data per user for reliable predictions)

---

## Tech Stack
- Backend: Django 5.0 + DRF + pytest + SQLite
- Frontend: Vite + React 18 + TypeScript + TanStack Query + Zustand + Tailwind CSS + React Flow
