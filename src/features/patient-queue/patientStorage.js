
import { patients } from './patientData'

const STORAGE_KEY = 'mediscribe_registered_patients'

export function getStoredPatients() {
  try {
    const stored = localStorage.getItem(STORAGE_KEY)
    const parsed = stored ? JSON.parse(stored) : []

    return Array.isArray(parsed) ? parsed : []
  } catch (error) {
    console.error('Could not read saved patients:', error)
    return []
  }
}

export function getAllPatients() {
  const savedPatients = getStoredPatients()
  const savedIds = new Set(savedPatients.map((patient) => patient.id))

  return [
    ...patients.filter((patient) => !savedIds.has(patient.id)),
    ...savedPatients,
  ]
}

export function addPatient(patient) {
  const existingPatients = getStoredPatients()

  const duplicate = existingPatients.some(
    (item) => item.id === patient.id
  )

  if (duplicate || patients.some((item) => item.id === patient.id)) {
    throw new Error('A patient with this ID already exists.')
  }

  const updatedPatients = [...existingPatients, patient]

  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(updatedPatients))
    window.dispatchEvent(new Event('mediscribe-patients-updated'))
  } catch (error) {
    console.error('Could not save patient:', error)
    throw new Error('Patient could not be saved in this browser.', { cause: error })
  }

  return patient
}

export function updatePatientStatus(patientId, newStatus) {
  const allowedStatuses = ['Waiting', 'In Consultation', 'Completed']

  if (!allowedStatuses.includes(newStatus)) {
    throw new Error('Invalid patient status.')
  }

  const allPatients = getAllPatients()

  const patient = allPatients.find(
    (item) => item.id === patientId
  )

  if (!patient) {
    throw new Error('Patient not found.')
  }

  const updatedPatient = {
    ...patient,
    status: newStatus,
  }

  const savedPatients = getStoredPatients()

  const updatedPatients = [
    ...savedPatients.filter((item) => item.id !== patientId),
    updatedPatient,
  ]

  try {
    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify(updatedPatients)
    )

    window.dispatchEvent(
      new Event('mediscribe-patients-updated')
    )
  } catch (error) {
    console.error('Could not update patient status:', error)
    throw new Error('Patient status could not be updated.', { cause: error })
  }

  return updatedPatient
}