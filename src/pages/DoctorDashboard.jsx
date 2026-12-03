
import { Users, Clock, AlertTriangle, CheckCircle } from 'lucide-react'

const patients = [
  {
    id: 'P001',
    name: 'Patient One',
    age: 45,
    symptoms: 'Chest discomfort, breathlessness',
    time: '10 min ago',
    risk: 'Red',
  },
  {
    id: 'P002',
    name: 'Patient Two',
    age: 32,
    symptoms: 'High fever, headache',
    time: '20 min ago',
    risk: 'Yellow',
  },
  {
    id: 'P003',
    name: 'Patient Three',
    age: 27,
    symptoms: 'Mild cough, cold',
    time: '35 min ago',
    risk: 'Green',
  },
]

const riskStyles = {
  Red: 'bg-red-100 text-red-700',
  Yellow: 'bg-yellow-100 text-yellow-700',
  Green: 'bg-green-100 text-green-700',
}

export default function DoctorDashboard() {
  const stats = [
    { title: 'Total Patients', value: '24', icon: Users, color: 'text-blue-600', bg: 'bg-blue-100' },
    { title: 'Waiting', value: '12', icon: Clock, color: 'text-orange-600', bg: 'bg-orange-100' },
    { title: 'High Risk', value: '03', icon: AlertTriangle, color: 'text-red-600', bg: 'bg-red-100' },
    { title: 'Completed', value: '09', icon: CheckCircle, color: 'text-green-600', bg: 'bg-green-100' },
  ]

  return (
    <div className="space-y-7">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">
          Welcome to MediScribe
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Monitor patient priorities and review clinical information.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {stats.map((stat) => {
          const Icon = stat.icon

          return (
            <div key={stat.title} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-slate-500">{stat.title}</p>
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

      <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 p-5">
          <div>
            <h2 className="font-bold text-slate-800">Patient Queue</h2>
            <p className="mt-1 text-xs text-slate-400">
              Sample patient records for frontend development
            </p>
          </div>
          <span className="rounded-lg bg-teal-50 px-3 py-2 text-xs font-semibold text-teal-700">
            3 patients
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full min-w-[650px] text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-5 py-4">Patient</th>
                <th className="px-5 py-4">Symptoms</th>
                <th className="px-5 py-4">Arrival</th>
                <th className="px-5 py-4">Priority</th>
              </tr>
            </thead>

            <tbody>
              {patients.map((patient) => (
                <tr key={patient.id} className="border-t border-slate-100 hover:bg-slate-50">
                  <td className="px-5 py-4">
                    <p className="font-semibold text-slate-800">{patient.name}</p>
                    <p className="mt-1 text-xs text-slate-400">
                      {patient.id} · {patient.age} years
                    </p>
                  </td>
                  <td className="px-5 py-4 text-slate-600">{patient.symptoms}</td>
                  <td className="px-5 py-4 text-slate-500">{patient.time}</td>
                  <td className="px-5 py-4">
                    <span className={`rounded-full px-3 py-1 text-xs font-bold ${riskStyles[patient.risk]}`}>
                      {patient.risk}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <p className="text-xs text-slate-400">
        Demo data only. Triage categories are illustrative and are not clinical assessments.
      </p>
    </div>
  )
}