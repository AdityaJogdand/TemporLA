import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import MainLayout from './layouts/MainLayout';
import Dashboard from './pages/Dashboard';
import ChatAssistant from './pages/ChatAssistant';
import ENAAnalysis from './pages/ENAAnalysis';
import TemporalAnalysis from './pages/TemporalAnalysis';
import Transitions from './pages/Transitions';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<MainLayout />}>
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="dashboard" element={<Dashboard />} />
          <Route path="ena" element={<ENAAnalysis />} />
          <Route path="temporal" element={<TemporalAnalysis />} />
          <Route path="transitions" element={<Transitions />} />
          <Route path="chat" element={<ChatAssistant />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
