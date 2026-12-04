
import { useState } from 'react'

export default function PatientDetailsForm({ onSubmit }) {
  const [formData, setFormData] = useState({
    patientId: '',
    name: '',
    age: '',
    gender: '',
    phone: '',
    bloodGroup: '',
    temperature: '',
    bloodPressure: '',
    pulse: '',
    oxygen: '',
    symptoms: '',
    medicalHistory: '',
    allergies: '',
    language: 'English',
  })

  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData((prev) => ({ ...prev, [name]: value }))
  }

  const handleSubmit = (e) => {
    e.preventDefault()

    if (!formData.name.trim() || !formData.age || !formData.symptoms.trim()) {
      alert('Please enter patient name, age and symptoms.')
      return
    }

    onSubmit?.(formData)
  }

  const inputStyle =
    'w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm outline-none transition focus:border-teal-500 focus:ring-2 focus:ring-teal-100'

  return (
    <form onSubmit={handleSubmit} className="space-y-7">
      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="mb-5 text-lg font-bold text-slate-800">
          Patient Information
        </h2>

        <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
          <Field label="Patient ID">
            <input name="patientId" value={formData.patientId} onChange={handleChange}
              placeholder="Enter patient ID" className={inputStyle} />
          </Field>

          <Field label="Full Name *">
            <input name="name" value={formData.name} onChange={handleChange}
              placeholder="Patient full name" required className={inputStyle} />
          </Field>

          <Field label="Age *">
            <input name="age" type="number" min="0" max="130" value={formData.age}
              onChange={handleChange} placeholder="Enter age" required className={inputStyle} />
          </Field>

          <Field label="Gender">
            <select name="gender" value={formData.gender} onChange={handleChange} className={inputStyle}>
              <option value="">Select gender</option>
              <option>Female</option>
              <option>Male</option>
              <option>Other</option>
              <option>Prefer not to say</option>
            </select>
          </Field>

          <Field label="Phone Number">
            <input name="phone" type="tel" maxLength="15" value={formData.phone} onChange={handleChange}
              placeholder="Enter phone number" className={inputStyle} />
          </Field>

          <Field label="Blood Group">
            <select name="bloodGroup" value={formData.bloodGroup} onChange={handleChange} className={inputStyle}>
              <option value="">Select blood group</option>
              {['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'].map((group) => (
                <option key={group}>{group}</option>
              ))}
            </select>
          </Field>
        </div>
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="mb-5 text-lg font-bold text-slate-800">
          Vital Signs
        </h2>

        <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">
          <Field label="Temperature (°C)">
            <input name="temperature" type="number" step="0.1" min="30" max="45" value={formData.temperature}
              onChange={handleChange} placeholder="e.g. 37.0" className={inputStyle} />
          </Field>

          <Field label="Blood Pressure (mmHg)">
            <input name="bloodPressure" value={formData.bloodPressure}
              onChange={handleChange} placeholder="e.g. 120/80" className={inputStyle} />
          </Field>

          <Field label="Pulse (bpm)">
            <input name="pulse" type="number" min="20" max="250" value={formData.pulse}
              onChange={handleChange} placeholder="e.g. 72" className={inputStyle} />
          </Field>

          <Field label="Oxygen Saturation (%)">
            <input name="oxygen" type="number" min="0" max="100" value={formData.oxygen}
              onChange={handleChange} placeholder="e.g. 98" className={inputStyle} />
          </Field>
        </div>
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="mb-5 text-lg font-bold text-slate-800">
          Clinical Information
        </h2>

        <div className="space-y-5">
          <Field label="Chief Complaint / Symptoms *">
            <textarea name="symptoms" value={formData.symptoms} onChange={handleChange}
              placeholder="Describe the patient's symptoms..." required rows={4}
              className={inputStyle} />
          </Field>

          <Field label="Previous Medical History">
            <textarea name="medicalHistory" value={formData.medicalHistory}
              onChange={handleChange} placeholder="Previous illnesses, surgeries, etc."
              rows={3} className={inputStyle} />
          </Field>

          <Field label="Known Allergies">
            <textarea name="allergies" value={formData.allergies}
              onChange={handleChange} placeholder="List known allergies or enter None"
              rows={2} className={inputStyle} />
          </Field>
        </div>
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="mb-4 text-lg font-bold text-slate-800">
          Preferred Language
        </h2>

        <select name="language" value={formData.language} onChange={handleChange}
          className={`${inputStyle} max-w-sm`}>
          <option>English</option>
          <option>Kannada</option>
          <option>Hindi</option>
          <option>Tamil</option>
          <option>Telugu</option>
          <option>Malayalam</option>
        </select>
      </section>

      <div className="flex justify-end">
        <button type="submit"
          className="rounded-xl bg-teal-600 px-8 py-3 font-semibold text-white shadow-sm transition hover:bg-teal-700">
          Save Patient Information
        </button>
      </div>
    </form>
  )
}

function Field({ label, children }) {
  return (
    <div className="space-y-2">
      <label className="block text-sm font-medium text-slate-600">
        {label}
      </label>
      {children}
    </div>
  )
}