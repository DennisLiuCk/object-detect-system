import React, { useState } from 'react';
import { Eye, BarChart3 } from 'lucide-react';
import VideoStream from './components/VideoStream';
import Dashboard from './components/Dashboard';

function App() {
  const [activeTab, setActiveTab] = useState('stream');

  return (
    <div className="min-h-screen bg-slate-900">
      {/* Header */}
      <header className="bg-slate-800 border-b border-slate-700">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <h1 className="text-2xl font-bold text-white flex items-center gap-2">
              <Eye className="w-8 h-8 text-blue-400" />
              即時物件偵測系統
            </h1>
            <div className="text-sm text-gray-400">
              Real-time Object Detection System
            </div>
          </div>
        </div>
      </header>

      {/* Navigation */}
      <nav className="bg-slate-800 border-b border-slate-700">
        <div className="container mx-auto px-4">
          <div className="flex gap-1">
            <TabButton
              icon={<Eye className="w-4 h-4" />}
              label="即時影像"
              active={activeTab === 'stream'}
              onClick={() => setActiveTab('stream')}
            />
            <TabButton
              icon={<BarChart3 className="w-4 h-4" />}
              label="數據儀表板"
              active={activeTab === 'dashboard'}
              onClick={() => setActiveTab('dashboard')}
            />
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-6">
        {activeTab === 'stream' && <VideoStream />}
        {activeTab === 'dashboard' && <Dashboard />}
      </main>

      {/* Footer */}
      <footer className="bg-slate-800 border-t border-slate-700 mt-12">
        <div className="container mx-auto px-4 py-4 text-center text-sm text-gray-400">
          <p>© 2024 Real-time Object Detection System | Powered by YOLOv8 & FastAPI</p>
        </div>
      </footer>
    </div>
  );
}

function TabButton({ icon, label, active, onClick }) {
  return (
    <button
      onClick={onClick}
      className={`flex items-center gap-2 px-6 py-3 font-medium transition-colors ${
        active
          ? 'bg-slate-700 text-white border-b-2 border-blue-400'
          : 'text-gray-400 hover:text-white hover:bg-slate-700'
      }`}
    >
      {icon}
      {label}
    </button>
  );
}

export default App;
