
import { useState } from 'react'
import { addPrescription } from '../features/prescriptions/prescriptionStorage'
import {
  FileText,
  Upload,
  Trash2,
  CheckCircle,
  AlertCircle,
} from 'lucide-react'
import { getAllPatients } from '../features/patient-queue/patientStorage'

export default function PrescriptionReview() {
  const patients = getAllPatients()

  const [selectedPatientId, setSelectedPatientId] = useState('')
  const [image, setImage] = useState(null)
  const [imageData, setImageData] = useState('')
  const [medicines, setMedicines] = useState([
    { name: '', dosage: '', frequency: '', duration: '' },
  ])
  const [reviewStatus, setReviewStatus] = useState('Pending')
  const [message, setMessage] = useState('')

  const selectedPatient = patients.find(
    (patient) => patient.id === selectedPatientId
  )

  const handleImageUpload = (e) => {
  const file = e.target.files?.[0]
  if (!file) return

  if (!file.type.startsWith('image/')) {
    setMessage('Please upload a valid image.')
    e.target.value = ''
    return
  }

  if (file.size > 3 * 1024 * 1024) {
    setMessage('Please choose an image smaller than 3 MB.')
    e.target.value = ''
    return
  }

  const reader = new FileReader()

  reader.onload = () => {
    setImageData(reader.result)
    setImage(reader.result)
    setReviewStatus('Pending')
    setMessage('')
  }

  reader.readAsDataURL(file)
}

  const updateMedicine = (index, field, value) => {
    setMedicines((current) =>
      current.map((medicine, i) =>
        i === index ? { ...medicine, [field]: value } : medicine
      )
    )
    setReviewStatus('Pending')
  }

  const addMedicine = () => {
    setMedicines((current) => [
      ...current,
      { name: '', dosage: '', frequency: '', duration: '' },
    ])
  }

  const removeMedicine = (index) => {
    setMedicines((current) =>
      current.filter((_, i) => i !== index)
    )
    setReviewStatus('Pending')
  }

    const handleApproval = () => {
  if (!selectedPatient) {
    setMessage('Please select a patient.')
    return
  }

  if (!imageData) {
    setMessage('Please upload a prescription image.')
    return
  }

  const validMedicines = medicines.every((medicine) =>
    Object.values(medicine).every((value) =>
      typeof value === 'string' && value.trim()
    )
  )

  if (!validMedicines) {
    setMessage('Please complete all medicine details.')
    return
  }

  try {
    addPrescription({
      patientId: selectedPatient.id,
      patientName: selectedPatient.name,
      imageData,
      medicines,
      status: 'Pending',
    })

    setReviewStatus('Saved')
    setMessage('Prescription saved successfully!')
  } catch (error) {
    setMessage(error.message)
  }
}

  return (
    <div className="space-y-6 pb-8">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">
          Prescription Review
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Review patient prescriptions and verify medicine details.
        </p>
      </div>

      <section className="rounded-2xl bg-white p-6 shadow-sm">
        <h2 className="mb-4 flex items-center gap-2 text-lg font-bold">
          <FileText className="text-teal-600" />
          Select Patient
        </h2>

        <select
          value={selectedPatientId}
          onChange={(e) => {
            setSelectedPatientId(e.target.value)
            setReviewStatus('Pending')
            setMessage('')
          }}
          className="w-full rounded-lg border border-slate-200 p-3"
        >
          <option value="">Choose a registered patient</option>
          {patients.map((patient) => (
            <option key={patient.id} value={patient.id}>
              {patient.id} — {patient.name}
            </option>
          ))}
        </select>

        {selectedPatient && (
          <div className="mt-4 grid gap-4 rounded-xl bg-slate-50 p-4 sm:grid-cols-3">
            <p><strong>Name:</strong> {selectedPatient.name}</p>
            <p><strong>Age:</strong> {selectedPatient.age}</p>
            <p><strong>Gender:</strong> {selectedPatient.gender}</p>
            <p><strong>Symptoms:</strong> {selectedPatient.symptoms}</p>
            <p><strong>Patient ID:</strong> {selectedPatient.id}</p>
            <p><strong>Status:</strong> {selectedPatient.status}</p>
          </div>
        )}
      </section>

      <section className="rounded-2xl bg-white p-6 shadow-sm">
        <h2 className="mb-4 text-lg font-bold">Prescription Image</h2>

        <label className="flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-slate-300 p-8 text-center hover:border-teal-500">
          <Upload size={32} className="mb-3 text-teal-600" />
          <span className="font-semibold">Upload prescription image</span>
          <span className="mt-1 text-sm text-slate-500">
            JPG, PNG or other image formats
          </span>
          <input
            type="file"
            accept="image/*"
            onChange={handleImageUpload}
            className="hidden"
          />
        </label>

        {image && (
          <img
            src={image}
            alt="Uploaded prescription"
            className="mt-5 max-h-96 rounded-xl border object-contain"
          />
        )}
      </section>

      <section className="rounded-2xl bg-white p-6 shadow-sm">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-lg font-bold">Medicine Details</h2>
          <button
            onClick={addMedicine}
            className="rounded-lg bg-teal-600 px-4 py-2 text-sm font-semibold text-white"
          >
            + Add Medicine
          </button>
        </div>

        <div className="space-y-5">
          {medicines.map((medicine, index) => (
            <div key={index} className="rounded-xl border p-4">
              <div className="mb-3 flex justify-between">
                <h3 className="font-semibold">Medicine {index + 1}</h3>
                {medicines.length > 1 && (
                  <button
                    onClick={() => removeMedicine(index)}
                    className="text-red-500"
                    aria-label="Remove medicine"
                  >
                    <Trash2 size={18} />
                  </button>
                )}
              </div>

              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
                {[
                  ['name', 'Medicine Name'],
                  ['dosage', 'Dosage'],
                  ['frequency', 'Frequency'],
                  ['duration', 'Duration'],
                ].map(([field, placeholder]) => (
                  <input
                    key={field}
                    placeholder={placeholder}
                    value={medicine[field]}
                    onChange={(e) =>
                      updateMedicine(index, field, e.target.value)
                    }
                    className="min-w-0 rounded-lg border p-3"
                  />
                ))}
              </div>
            </div>
          ))}
        </div>
      </section>

      <section className="rounded-2xl bg-white p-6 shadow-sm">
        <h2 className="mb-4 font-bold">Doctor Verification</h2>

        <div className="mb-4 flex items-center gap-2">
          {reviewStatus === 'Saved' ? (
            <CheckCircle className="text-green-600" />
          ) : (
            <AlertCircle className="text-amber-500" />
          )}
          <span className="font-semibold">
            Review Status: {reviewStatus}
          </span>
        </div>

        {message && (
          <p role="status" className="mb-4 rounded-lg bg-teal-50 p-3 text-sm text-teal-800">
            {message}
          </p>
        )}

        <button
          onClick={handleApproval}
          className="w-full rounded-xl bg-teal-600 px-6 py-3 font-semibold text-white hover:bg-teal-700"
        >
          Save Prescription Review
        </button>

        <p className="mt-3 text-xs text-slate-500">
          Prototype only. No OCR, medication validation, electronic
          signature or actual prescription approval is performed.
        </p>
      </section>
    </div>
  )
}