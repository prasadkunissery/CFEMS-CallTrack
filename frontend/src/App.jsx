import React, { useEffect } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import EntryPage from './pages/EntryPage';
import DashboardPage from './pages/DashboardPage';
import ReportsPage from './pages/ReportsPage';
import ConfigPage from './pages/ConfigPage';
import axios from 'axios';

function App() {
    useEffect(() => {
        // Seed data on app load if needed
        axios.post('/api/seed-data').catch(err => console.log('Seed check skipped'));
    }, []);

    return (
        <Routes>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/entry" element={<EntryPage />} />
            <Route path="/reports" element={<ReportsPage />} />
            <Route path="/config" element={<ConfigPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
    );
}

export default App;
