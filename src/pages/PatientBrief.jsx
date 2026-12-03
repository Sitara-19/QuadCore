
import { useLocation, useNavigate } from 'react-router-dom'
import {
  ArrowLeft,
  User,
  Activity,
  HeartPulse,
  AlertTriangle,
  ClipboardList,
} from 'lucide-react'

export default function PatientBrief() {
  const location = useLocation()
  const navigate = useNavigate()

  const patient = location.state?.patient

  if (!patient) {
    return (
      <div className="rounded-2xl bg-white p-8 shadow-sm">
        <h1 className="text-2xl font-bold text-slate-800">
          Patient Not Found
        </h1>
        <p className="mt-2 text-slate-500">
          No patient information was received. Please select a patient
          from the Doctor Dashboard.
        </p>
        <button
          onClick={() => navigate('/doctor-dashboard')}
          className="mt-5 rounded-lg bg-teal-600 px-5 py-2 text-white hover:bg-teal-700"
        >
          Back to Dashboard
        </button>
      </div>
    )
  }

  const priorityStyles = {
    Red: 'bg-red-100 text-red-700',
    Yellow: 'bg-yellow-100 text-yellow-700',
    Green: 'bg-green-100 text-green-700',
    Unassessed: 'bg-slate-100 text-slate-700',
  }

  const priorityStyle =
    priorityStyles[patient.priority] ||
    'bg-slate-100 text-slate-700'

  const details = [
    { label: 'Patient ID', value: patient.id },
    { label: 'Age', value: patient.age ? `${patient.age} years` : 'Not recorded' },
    { label: 'Gender', value: patient.gender },
    { label: 'Phone', value: patient.phone },
    { label: 'Blood Group', value: patient.bloodGroup },
    { label: 'Arrival Time', value: patient.time },
  ]

  const vitalSigns = [
    { label: 'Blood Pressure', value: patient.bloodPressure, unit: '' },
    { label: 'Pulse', value: patient.pulse, unit: ' bpm' },
    { label: 'Temperature', value: patient.temperature, unit: ' °C' },
    { label: 'Oxygen Saturation', value: patient.oxygen, unit: '%' },
  ]

  const displayValue = (value) =>
    value !== undefined && value !== null && value !== ''
      ? value
      : 'Not recorded'

  return (
    <div className="space-y-6 pb-8">
      <button
        onClick={() => navigate(-1)}
        className="flex items-center gap-2 text-sm font-medium text-teal-700 hover:text-teal-900"
      >
        <ArrowLeft size={18} />
        Back to Dashboard
      </button>

      <div className="rounded-2xl bg-white p-6 shadow-sm">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <div className="flex items-center gap-3">
              <User className="text-teal-600" size={28} />
              <h1 className="text-2xl font-bold text-slate-800">
                {patient.name || 'Unknown Patient'}
              </h1>
            </div>
            <p className="mt-2 text-sm text-slate-500">
              Patient ID: {displayValue(patient.id)}
            </p>
          </div>

          <div className="flex flex-wrap gap-2">
            <span className={`rounded-full px-4 py-2 text-sm font-semibold ${priorityStyle}`}>
              {patient.priority || 'Unassessed'}
            </span>
            <span className="rounded-full bg-blue-100 px-4 py-2 text-sm font-semibold text-blue-700">
              {patient.status || 'Waiting'}
            </span>
          </div>
        </div>
      </div>

      <section className="rounded-2xl bg-white p-6 shadow-sm">
        <h2 className="mb-5 flex items-center gap-2 text-lg font-bold text-slate-800">
          <User className="text-teal-600" />
          Patient Information
        </h2>

        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {details.map((item) => (
            <div key={item.label}>
              <p className="text-sm text-slate-500">{item.label}</p>
              <p className="mt-1 font-semibold text-slate-800">
                {displayValue(item.value)}
              </p>
            </div>
          ))}
        </div>
      </section>

      <section className="rounded-2xl bg-white p-6 shadow-sm">
        <h2 className="mb-5 flex items-center gap-2 text-lg font-bold text-slate-800">
          <Activity className="text-teal-600" />
          Symptoms
        </h2>
        <p className="rounded-lg bg-slate-50 p-4 text-slate-700">
          {displayValue(patient.symptoms)}
        </p>
      </section>

      <section className="rounded-2xl bg-white p-6 shadow-sm">
        <h2 className="mb-5 flex items-center gap-2 text-lg font-bold text-slate-800">
          <HeartPulse className="text-teal-600" />
          Vital Signs
        </h2>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {vitalSigns.map((item) => (
            <div key={item.label} className="rounded-xl bg-slate-50 p-4">
              <p className="text-sm text-slate-500">{item.label}</p>
              <p className="mt-2 text-xl font-bold text-slate-800">
                {displayValue(item.value)}
                {item.value !== undefined &&
                item.value !== null &&
                item.value !== ''
                  ? item.unit
                  : ''}
              </p>
            </div>
          ))}
        </div>
      </section>

      <section className="rounded-2xl bg-white p-6 shadow-sm">
        <h2 className="mb-5 flex items-center gap-2 text-lg font-bold text-slate-800">
          <ClipboardList className="text-teal-600" />
          Medical History
        </h2>
        <p className="text-slate-700">
          {displayValue(patient.medicalHistory)}
        </p>

        <div className="mt-5 border-t border-slate-100 pt-5">
          <h3 className="mb-2 font-semibold text-slate-800">
            Allergies
          </h3>
          <p className="text-slate-700">
            {displayValue(patient.allergies)}
          </p>
        </div>
      </section>

      <section className="rounded-2xl border border-amber-200 bg-amber-50 p-5">
        <h2 className="flex items-center gap-2 font-bold text-amber-800">
          <AlertTriangle size={20} />
          Clinical Assessment
        </h2>
        <p className="mt-2 text-sm text-amber-800">
          Priority: {patient.priority || 'Unassessed'}.
          {patient.priority === 'Unassessed'
            ? ' A qualified healthcare professional must assess and assign triage priority.'
            : ' Verify the recorded priority through clinical assessment.'}
        </p>
      </section>
    </div>
  )
}