
import { useEffect, useState } from 'react'
import { FileText, RefreshCw } from 'lucide-react'
import { getPrescriptions } from '../features/prescriptions/prescriptionStorage'

export default function PrescriptionHistory() {
  const [prescriptions, setPrescriptions] = useState(() => getPrescriptions())

  useEffect(() => {
    const loadPrescriptions = () => {
      setPrescriptions(getPrescriptions())
    }

    window.addEventListener('mediscribe-prescriptions-updated', loadPrescriptions)
    window.addEventListener('storage', loadPrescriptions)
    return () => {
      window.removeEventListener('mediscribe-prescriptions-updated', loadPrescriptions)
      window.removeEventListener('storage', loadPrescriptions)
    }
  }, [])

  const loadPrescriptions = () => {
    setPrescriptions(getPrescriptions())
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">
            Prescription History
          </h1>
          <p className="text-sm text-slate-500">
            View all saved prescription reviews.
          </p>
        </div>

        <button
          onClick={loadPrescriptions}
          className="flex items-center gap-2 rounded-lg border px-4 py-2 text-sm"
        >
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      {prescriptions.length === 0 ? (
        <div className="rounded-2xl bg-white p-10 text-center shadow-sm">
          <FileText className="mx-auto mb-3 text-slate-400" size={40} />
          <h2 className="font-semibold text-slate-700">
            No saved prescriptions
          </h2>
          <p className="mt-2 text-sm text-slate-500">
            Saved prescription reviews will appear here.
          </p>
        </div>
      ) : (
        <div className="overflow-x-auto rounded-2xl bg-white shadow-sm">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-600">
              <tr>
                <th className="p-4">Prescription ID</th>
                <th className="p-4">Patient</th>
                <th className="p-4">Medicines</th>
                <th className="p-4">Date</th>
                <th className="p-4">Status</th>
              </tr>
            </thead>

            <tbody>
              {prescriptions.map((item) => (
                <tr key={item.id} className="border-t">
                  <td className="p-4 font-medium">{item.id}</td>
                  <td className="p-4">
                    {item.patientName}
                    <p className="text-xs text-slate-500">
                      {item.patientId}
                    </p>
                  </td>
                  <td className="p-4">
                    {item.medicines?.length || 0} medicines
                  </td>
                  <td className="p-4">
                    {new Date(item.savedAt).toLocaleDateString()}
                  </td>
                  <td className="p-4">
                    <span className="rounded-full bg-amber-100 px-3 py-1 text-xs font-semibold text-amber-700">
                      {item.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}