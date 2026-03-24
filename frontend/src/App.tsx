import { Routes, Route, Link } from 'react-router-dom'
import { Sparkles, Image as ImageIcon, History, Settings } from 'lucide-react'
import Home from './pages/Home'
import HistoryPage from './pages/History'
import Header from './components/Header'

function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-secondary-50">
      <Header />

      <main className="container mx-auto px-4 py-8">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/history" element={<HistoryPage />} />
        </Routes>
      </main>

      <footer className="mt-12 border-t border-secondary-200 bg-white/50">
        <div className="container mx-auto px-4 py-6">
          <div className="flex flex-col md:flex-row justify-between items-center">
            <div className="flex items-center space-x-2 mb-4 md:mb-0">
              <Sparkles className="h-6 w-6 text-primary-600" />
              <span className="text-lg font-semibold text-secondary-800">
                Abstract Copywriting Generator
              </span>
            </div>
            <div className="text-sm text-secondary-600">
              <p>Powered by AI • Generate creative copywriting and images</p>
              <p className="mt-1">© {new Date().getFullYear()} All rights reserved</p>
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
}

export default App