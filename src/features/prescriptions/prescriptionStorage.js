
const STORAGE_KEY = 'mediscribe_prescriptions'

export function getPrescriptions() {
  try {
    const stored = localStorage.getItem(STORAGE_KEY)
    if (!stored) return []
    const parsed = JSON.parse(stored)
    return Array.isArray(parsed) ? parsed : []
  } catch (error) {
    console.error('Could not load prescriptions:', error)
    return []
  }
}

export function addPrescription(prescription) {
  const prescriptions = getPrescriptions()

  const newPrescription = {
    ...prescription,
    id: `RX${Date.now()}`,
    savedAt: new Date().toISOString(),
  }

  try {
    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify([...prescriptions, newPrescription])
    )

    window.dispatchEvent(
      new Event('mediscribe-prescriptions-updated')
    )

    return newPrescription
  } catch (error) {
    console.error('Could not save prescription:', error)
    throw new Error('Prescription could not be saved in this browser.', { cause: error })
  }
}

export function updatePrescriptionStatus(id, status) {
  const prescriptions = getPrescriptions()

  const updated = prescriptions.map((prescription) =>
    prescription.id === id
      ? { ...prescription, status }
      : prescription
  )

  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(updated))
    window.dispatchEvent(
      new Event('mediscribe-prescriptions-updated')
    )
  } catch (error) {
    throw new Error('Could not update prescription status.', { cause: error })
  }
}