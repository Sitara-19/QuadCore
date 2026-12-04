
import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  ClipboardList,
  FileText,
  Pill,
  Activity,
  Stethoscope,
  Settings,
  HelpCircle,
  HeartPulse,
} from 'lucide-react'

const navigation = [
  { name: 'Doctor Dashboard', path: '/dashboard', icon: LayoutDashboard },
  { name: 'Nurse Intake', path: '/intake', icon: ClipboardList },
  { name: 'Patient Brief', path: '/patient-brief', icon: FileText },
  { name: 'Prescription Review', path: '/prescription-review', icon: Pill },
  {
  name: 'Prescription History',
  path: '/prescription-history',
  icon: FileText,
},
]

export default function Sidebar({ onNavigate }) {
  return (
    <aside className="flex h-screen w-64 shrink-0 flex-col bg-slate-950 text-white">
      <div className="flex items-center gap-3 border-b border-slate-800 px-6 py-6">
        <div className="rounded-xl bg-teal-500 p-2">
          <HeartPulse size={25} />
        </div>
        <div>
          <h1 className="text-xl font-bold">MediScribe</h1>
          <p className="text-xs text-slate-400">Healthcare Intelligence</p>
        </div>
      </div>

      <div className="px-4 pt-7">
        <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-widest text-slate-500">
          Main Menu
        </p>

        <nav className="space-y-2">
          {navigation.map(({ name, path, icon: Icon }) => (
            <NavLink
              key={path}
              to={path}
              onClick={onNavigate}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-xl px-4 py-3 text-sm font-medium transition ${
                  isActive
                    ? 'bg-teal-500 text-white shadow-lg shadow-teal-950/30'
                    : 'text-slate-400 hover:bg-slate-800 hover:text-white'
                }`
              }
            >
              <Icon size={19} />
              {name}
            </NavLink>
          ))}
        </nav>
      </div>

      <div className="mt-auto space-y-2 border-t border-slate-800 p-4">
        <button className="flex w-full items-center gap-3 rounded-xl px-4 py-3 text-sm text-slate-400 hover:bg-slate-800 hover:text-white">
          <HelpCircle size={19} />
          Help & Support
        </button>
        <button className="flex w-full items-center gap-3 rounded-xl px-4 py-3 text-sm text-slate-400 hover:bg-slate-800 hover:text-white">
          <Settings size={19} />
          Settings
        </button>

        <div className="mt-4 flex items-center gap-3 rounded-xl bg-slate-900 p-3">
          <div className="rounded-full bg-teal-500/20 p-2 text-teal-400">
            <Stethoscope size={20} />
          </div>
          <div>
            <p className="text-sm font-semibold">Medical Team</p>
            <p className="text-xs text-slate-500">Healthcare Staff</p>
          </div>
          <Activity size={16} className="ml-auto text-green-400" />
        </div>
      </div>
    </aside>
  )
}