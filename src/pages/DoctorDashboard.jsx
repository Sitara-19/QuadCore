
import { useEffect, useMemo, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { updatePatientStatus } from '../features/patient-queue/patientStorage'
import {
  Users,
  Clock,
  AlertTriangle,
  CheckCircle,
  Search,
  Eye,
  Filter,
} from 'lucide-react'

import { getAllPatients } from '../features/patient-queue/patientStorage'

const priorityOrder = {
  Red: 1,
  Yellow: 2,
  Green: 3,
  Unassessed: 4,
}

const priorityStyles = {
  Red: 'bg-red-100 text-red-700',
  Yellow: 'bg-yellow-100 text-yellow-700',
  Green: 'bg-green-100 text-green-700',
  Unassessed: 'bg-slate-100 text-slate-600',
}

export default function DoctorDashboard() {
  const [searchParams] = useSearchParams()
  const [search, setSearch] = useState(searchParams.get('search') || '')
  const [priorityFilter, setPriorityFilter] = useState('All')
  const [statusFilter, setStatusFilter] = useState('All')

  const navigate = useNavigate()
    const [patientList, setPatientList] = useState(() => getAllPatients())

useEffect(() => {
  const refreshPatients = () => {
    setPatientList(getAllPatients())
  }

  window.addEventListener('storage', refreshPatients)
  window.addEventListener('mediscribe-patients-updated', refreshPatients)

  return () => {
    window.removeEventListener('storage', refreshPatients)
    window.removeEventListener('mediscribe-patients-updated', refreshPatients)
  }
}, [])


  const handleStatusChange = (patientId, newStatus) => {
  try {
    updatePatientStatus(patientId, newStatus)
    setPatientList(getAllPatients())
  } catch (error) {
    alert(error.message)
  }
}
  const filteredPatients = useMemo(() => {
    return [...patientList]
      .filter((patient) => {
        const searchText = search.trim().toLowerCase()
        const name = String(patient.name || '').toLowerCase()
        const id = String(patient.id || '').toLowerCase()
        const symptoms = String(patient.symptoms || '').toLowerCase()

        const matchesSearch =
          name.includes(searchText) ||
          id.includes(searchText) ||
          symptoms.includes(searchText)

        const matchesPriority =
          priorityFilter === 'All' ||
          patient.priority === priorityFilter

        const matchesStatus =
          statusFilter === 'All' ||
          patient.status === statusFilter

        return matchesSearch && matchesPriority && matchesStatus
      })
      .sort(
        (a, b) =>
          (priorityOrder[a.priority] ?? 99) -
          (priorityOrder[b.priority] ?? 99)
      )
  }, [search, priorityFilter, statusFilter, patientList])

  const stats = [
    {
      title: 'Total Patients',
      value: patientList.length,
      icon: Users,
      color: 'text-blue-600',
      bg: 'bg-blue-100',
    },
    {
      title: 'Waiting',
      value: patientList.filter((p) => p.status === 'Waiting').length,
      icon: Clock,
      color: 'text-orange-600',
      bg: 'bg-orange-100',
    },
    {
      title: 'High Priority',
      value: patientList.filter((p) => p.priority === 'Red').length,
      icon: AlertTriangle,
      color: 'text-red-600',
      bg: 'bg-red-100',
    },
    {
      title: 'Completed',
      value: patientList.filter((p) => p.status === 'Completed').length,
      icon: CheckCircle,
      color: 'text-green-600',
      bg: 'bg-green-100',
    },
  ]

  return (
    <div className="space-y-7">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">
          Doctor Dashboard
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Monitor patient queues and review clinical information.
        </p>
      </div>

      {/* Statistics */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {stats.map((stat) => {
          const Icon = stat.icon

          return (
            <div
              key={stat.title}
              className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-slate-500">
                    {stat.title}
                  </p>
                  <h2 className="mt-2 text-3xl font-bold text-slate-800">
                    {stat.value}
                  </h2>
                </div>

                <div className={`rounded-xl p-3 ${stat.bg}`}>
                  <Icon size={23} className={stat.color} />
                </div>
              </div>
            </div>
          )
        })}
      </div>

      {/* Patient Queue */}
      <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-100 p-5">
          <div>
            <h2 className="font-bold text-slate-800">
              Patient Queue
            </h2>
            <p className="mt-1 text-xs text-slate-400">
              Demonstration records sorted by assigned priority
            </p>
          </div>

          <div className="flex flex-wrap gap-2">
            {/* Search */}
            <div className="flex items-center gap-2 rounded-xl border border-slate-200 px-3 py-2">
              <Search size={17} className="text-slate-400" />
              <input
                type="text"
                placeholder="Search patient..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-36 text-sm outline-none"
              />
            </div>

            {/* Priority Filter */}
            <div className="flex items-center gap-2 rounded-xl border border-slate-200 px-3 py-2">
              <Filter size={16} className="text-slate-400" />
              <select
                value={priorityFilter}
                onChange={(e) => setPriorityFilter(e.target.value)}
                className="bg-transparent text-sm outline-none"
              >
                <option value="All">All priorities</option>
                <option value="Red">Red</option>
                <option value="Yellow">Yellow</option>
                <option value="Green">Green</option>
                <option value="Unassessed">Unassessed</option>
              </select>
            </div>

            {/* Status Filter */}
            <div className="flex items-center gap-2 rounded-xl border border-slate-200 px-3 py-2">
              <select
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="bg-transparent text-sm outline-none"
              >
                <option value="All">All statuses</option>
                <option value="Waiting">Waiting</option>
                <option value="In Consultation">In Consultation</option>
                <option value="Completed">Completed</option>
              </select>
            </div>
          </div>
        </div>

        {/* Priority Legend */}
        <div className="flex flex-wrap gap-4 bg-slate-50 px-5 py-4 text-xs font-medium">
          <span className="text-red-600">● Red - High priority</span>
          <span className="text-yellow-600">● Yellow - Moderate priority</span>
          <span className="text-green-600">● Green - Lower priority</span>
        </div>
          <span className="text-slate-600">
            ● Unassessed - Awaiting clinical assessment
          </span>

        {/* Patient Table */}
        <div className="overflow-x-auto">
          <table className="w-full min-w-[750px] text-left text-sm">
            <thead className="bg-white text-xs uppercase text-slate-500">
              <tr>
                <th className="px-5 py-4">Patient</th>
                <th className="px-5 py-4">Symptoms</th>
                <th className="px-5 py-4">Arrival</th>
                <th className="px-5 py-4">Status</th>
                <th className="px-5 py-4">Priority</th>
                <th className="px-5 py-4">Action</th>
              </tr>
            </thead>

            <tbody>
              {filteredPatients.map((patient) => (
                <tr
                  key={patient.id}
                  className="border-t border-slate-100 hover:bg-slate-50"
                >
                  <td className="px-5 py-4">
                    <p className="font-semibold text-slate-800">
                      {patient.name}
                    </p>
                    <p className="mt-1 text-xs text-slate-400">
                      {patient.id} · {patient.age} years
                    </p>
                  </td>

                  <td className="max-w-xs px-5 py-4 text-slate-600">
                    {patient.symptoms}
                  </td>

                  <td className="px-5 py-4 text-slate-500">
                    {patient.time}
                  </td>

                  <td className="px-4 py-4">
  <select
    value={patient.status || 'Waiting'}
    onChange={(e) =>
      handleStatusChange(patient.id, e.target.value)
    }
    className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm font-medium text-slate-700 outline-none focus:border-teal-500"
  >
    <option value="Waiting">Waiting</option>
    <option value="In Consultation">In Consultation</option>
    <option value="Completed">Completed</option>
  </select>
</td>

                  <td className="px-5 py-4">
                    <span
                      className={`rounded-full px-3 py-1 text-xs font-bold ${
                        priorityStyles[patient.priority] ||
                        'bg-slate-100 text-slate-600'
                      }`}
                    >
                      {patient.priority}
                    </span>
                  </td>

                  <td className="px-5 py-4">
                    <button
                      onClick={() =>
                        navigate('/patient-brief', {
                          state: { patient },
                        })
                      }
                      className="flex items-center gap-2 rounded-lg bg-teal-50 px-3 py-2 text-xs font-semibold text-teal-700 hover:bg-teal-100"
                    >
                      <Eye size={15} />
                      View
                    </button>
                  </td>
                </tr>
              ))}

              {filteredPatients.length === 0 && (
                <tr>
                  <td
                    colSpan="6"
                    className="px-5 py-10 text-center text-slate-500"
                  >
                    No patients found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>

      <p className="text-xs text-slate-400">
        Demonstration data only. Priority assignments are not generated
        by a validated triage algorithm.
      </p>
    </div>
  )
}