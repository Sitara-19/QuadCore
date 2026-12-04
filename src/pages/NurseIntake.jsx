
import { useState } from 'react'
import PatientDetailsForm from '../components/forms/PatientDetailsForm'
import VoiceRecorder from '../components/VoiceRecorder'
import CameraCapture from '../components/CameraCapture'
import { addPatient } from '../features/patient-queue/patientStorage'
import VoiceTranscription from '../components/VoiceTranscription'

function generatePatientId() {
  return `P${Date.now()}`
}

export default function NurseIntake() {
  const [patientDetails, setPatientDetails] = useState(null)
  const [recordingBlob, setRecordingBlob] = useState(null)
  const [capturedImage, setCapturedImage] = useState(null)
  const [message, setMessage] = useState('')
  const [savedPatient, setSavedPatient] = useState(null)
  const [voiceSymptoms, setVoiceSymptoms] = useState('')

  const handleSave = (data) => {
    setPatientDetails(data)
    setSavedPatient(null)
    setMessage('Patient information captured. Complete intake submission to add the patient to the queue.')
  }

  const handleSubmitIntake = () => {
    if (!patientDetails) {
      setMessage('Please save patient details first.')
      return
    }

    if (!recordingBlob && !capturedImage) {
      setMessage('Please add a voice recording or prescription image.')
      return
    }

    const patientId =
      patientDetails.patientId?.trim() || generatePatientId()

    const newPatient = {
      id: patientId,
      name: patientDetails.name.trim(),
      age: Number(patientDetails.age),
      gender: patientDetails.gender || 'Not specified',
      phone: patientDetails.phone || '',
      bloodGroup: patientDetails.bloodGroup || '',
      symptoms: (
  voiceSymptoms || patientDetails.symptoms
).trim(),
      time: new Date().toLocaleTimeString([], {
        hour: '2-digit',
        minute: '2-digit',
      }),
      priority: 'Unassessed',
      status: 'Waiting',
      bloodPressure: patientDetails.bloodPressure || 'Not recorded',
      pulse: patientDetails.pulse
        ? Number(patientDetails.pulse)
        : null,
      temperature: patientDetails.temperature
        ? Number(patientDetails.temperature)
        : null,
      oxygen: patientDetails.oxygen
        ? Number(patientDetails.oxygen)
        : null,
      medicalHistory: patientDetails.medicalHistory || 'Not recorded',
      allergies: patientDetails.allergies || 'Not recorded',
      language: patientDetails.language || 'English',
      hasVoiceRecording: Boolean(recordingBlob),
      hasPrescriptionImage: Boolean(capturedImage),
      registeredAt: new Date().toISOString(),
    }

    try {
      addPatient(newPatient)

      setSavedPatient(newPatient)
      setMessage(
        `Patient ${newPatient.name} has been added to the Doctor Dashboard.`
      )

      console.log('Patient intake saved:', newPatient)
    } catch (error) {
      setMessage(error.message)
    }
  }

  return (
    <div className="space-y-6 pb-8">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">
          Patient Intake
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Register patients and collect clinical information.
        </p>
      </div>

      <PatientDetailsForm onSubmit={handleSave} />
      <VoiceTranscription
  onTranscript={setVoiceSymptoms}
/>

      {patientDetails && (
        <div className="rounded-xl border border-green-200 bg-green-50 p-4 text-green-800">
          Patient details captured successfully.
        </div>
      )}

      <VoiceRecorder
        onRecordingComplete={(blob) => {
          setRecordingBlob(blob)
          setMessage('')
        }}
      />

      <CameraCapture
        onImageCapture={(image) => {
          setCapturedImage(image)
          setMessage('')
        }}
      />

      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="mb-4 text-lg font-bold text-slate-800">
          Intake Submission Summary
        </h2>

        <div className="space-y-3 text-sm">
          <div className="flex justify-between">
            <span className="text-slate-600">Patient details</span>
            <span>{patientDetails ? 'Ready' : 'Not added'}</span>
          </div>

          <div className="flex justify-between">
            <span className="text-slate-600">Voice recording</span>
            <span>{recordingBlob ? 'Attached' : 'Not attached'}</span>
          </div>

          <div className="flex justify-between">
            <span className="text-slate-600">Prescription image</span>
            <span>{capturedImage ? 'Attached' : 'Not attached'}</span>
          </div>
        </div>

        {message && (
          <p
            role="status"
            className="mt-5 rounded-lg bg-teal-50 p-3 text-sm text-teal-800"
          >
            {message}
          </p>
        )}

        {savedPatient && (
          <p className="mt-3 text-sm font-medium text-green-700">
            Patient ID: {savedPatient.id}
          </p>
        )}

        <button
          type="button"
          onClick={handleSubmitIntake}
          disabled={Boolean(savedPatient)}
          className="mt-6 w-full rounded-xl bg-teal-600 px-6 py-3 font-semibold text-white transition hover:bg-teal-700 disabled:cursor-not-allowed disabled:bg-slate-400"
        >
          {savedPatient ? 'Patient Added to Queue' : 'Submit Patient Intake'}
        </button>
      </div>
    </div>
  )
}