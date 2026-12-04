
import { useState } from 'react'
import { Outlet, useLocation, useNavigate } from 'react-router-dom'
import { Bell, Search, Menu } from 'lucide-react'
import Sidebar from './Sidebar'

const pageTitles = {
  '/dashboard': 'Doctor Dashboard',
  '/intake': 'Nurse Intake',
  '/patient-brief': 'Patient Brief',
  '/prescription-review': 'Prescription Review',
  '/prescription-history': 'Prescription History',
}

export default function AppLayout() {
  const location = useLocation()
  const navigate = useNavigate()
  const [menuOpen, setMenuOpen] = useState(false)
  const [headerSearch, setHeaderSearch] = useState('')
  const title = pageTitles[location.pathname] || 'MediScribe'

  const submitHeaderSearch = (event) => {
    event.preventDefault()
    const query = headerSearch.trim()
    navigate(query ? `/dashboard?search=${encodeURIComponent(query)}` : '/dashboard')
  }

  return (
    <div className="flex min-h-screen bg-slate-100">
      <aside className="hidden md:block">
        <Sidebar />
      </aside>

      <div className="min-w-0 flex-1">
        <header className="sticky top-0 z-10 flex h-20 items-center justify-between border-b border-slate-200 bg-white px-5 md:px-8">
          <div className="flex items-center gap-3">
            <button
              type="button"
              aria-label="Open navigation menu"
              aria-expanded={menuOpen}
              onClick={() => setMenuOpen(true)}
              className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 md:hidden"
            >
              <Menu size={22} />
            </button>
            <div>
              <h2 className="text-lg font-bold text-slate-800">{title}</h2>
              <p className="hidden text-xs text-slate-400 sm:block">
                Healthcare Management System
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3 md:gap-5">
            <form
              onSubmit={submitHeaderSearch}
              className="hidden items-center gap-2 rounded-xl bg-slate-100 px-3 py-2 md:flex"
            >
              <Search size={17} className="text-slate-400" />
              <input
                type="text"
                placeholder="Search patients..."
                value={headerSearch}
                onChange={(event) => setHeaderSearch(event.target.value)}
                className="w-36 bg-transparent text-sm outline-none"
              />
            </form>

            <button
              aria-label="Notifications"
              className="relative rounded-xl p-2 text-slate-600 hover:bg-slate-100"
            >
              <Bell size={21} />
              <span className="absolute right-1 top-1 h-2 w-2 rounded-full bg-red-500" />
            </button>

            <div className="flex items-center gap-2">
              <div className="flex h-10 w-10 items-center justify-center rounded-full bg-teal-100 font-bold text-teal-700">
                MD
              </div>
              <div className="hidden sm:block">
                <p className="text-sm font-semibold text-slate-800">
                  Medical Staff
                </p>
                <p className="text-xs text-slate-400">Administrator</p>
              </div>
            </div>
          </div>
        </header>

        <main className="p-5 md:p-8">
          <Outlet />
        </main>
      </div>

      {menuOpen && (
        <div className="fixed inset-0 z-40 md:hidden">
          <button
            type="button"
            aria-label="Close navigation menu"
            className="absolute inset-0 bg-slate-950/50"
            onClick={() => setMenuOpen(false)}
          />
          <div className="relative h-full w-64 shadow-2xl">
            <Sidebar onNavigate={() => setMenuOpen(false)} />
          </div>
        </div>
      )}
    </div>
  )
}