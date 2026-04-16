import { NavLink, Outlet, useLocation } from 'react-router-dom'

const navItems = [
  { path: '/dashboard', label: 'Dashboard' },
  { path: '/assets', label: 'Assets' },
  { path: '/employees', label: 'Employees' },
  { path: '/assignments', label: 'Assignments' },
  { path: '/licenses', label: 'Licenses' },
]

export function AppLayout() {
  const location = useLocation()
  const activeItem = navItems.find((item) => location.pathname.startsWith(item.path))

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <h1>AssetTracker Pro</h1>
        <p>Internal Operations Suite</p>
        <nav>
          {navItems.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </aside>

      <main className="main-panel">
        <header className="page-header">
          <h2>{activeItem?.label ?? 'Dashboard'}</h2>
          <p>Professional Asset & Inventory Tracker</p>
        </header>
        <section className="page-body">
          <Outlet />
        </section>
      </main>
    </div>
  )
}
