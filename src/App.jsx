
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'

import AppLayout from './components/layout/AppLayout'
import DoctorDashboard from './pages/DoctorDashboard'
import NurseIntake from './pages/NurseIntake'
import PatientBrief from './pages/PatientBrief'
import PrescriptionReview from './pages/PrescriptionReview'
import PrescriptionHistory from './pages/PrescriptionHistory'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<DoctorDashboard />} />
          <Route path="/intake" element={<NurseIntake />} />
          <Route path="/patient-brief" element={<PatientBrief />} />
          <Route path="/prescription-review" element={<PrescriptionReview />} />
          <Route path="/prescription-history" element={<PrescriptionHistory />} />
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Route>
      </Routes>

    </BrowserRouter>
  )
}

export default App