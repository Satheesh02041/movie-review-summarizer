import { Routes, Route, Navigate } from 'react-router-dom'
import Navbar from './components/Navbar'
import UploadPage from './pages/UploadPage'
import SummaryPage from './pages/SummaryPage'
import BackgroundAnimation from './components/BackgroundAnimation'

export default function App() {
  return (
    <div className="bg-cinema-bg text-cinema-text min-h-screen relative z-0">
      <BackgroundAnimation />
      <Navbar />
      <main className="pt-24 pb-12">
        <Routes>
          <Route path="/" element={<UploadPage />} />

          <Route path="/summary" element={<SummaryPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </div>
  )
}
