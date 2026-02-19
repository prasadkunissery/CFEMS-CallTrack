import React, { useState } from 'react';
import EntryForm from '../components/EntryForm';
import HistoryTable from '../components/HistoryTable';
import Layout from '../layout/Layout';

const EntryPage = () => {
    const [selectedRecord, setSelectedRecord] = useState(null);
    const [refreshTrigger, setRefreshTrigger] = useState(0);

    const handleSaveSuccess = () => {
        setRefreshTrigger(prev => prev + 1);
    };

    const handleRowClick = (record) => {
        setSelectedRecord(record);
        window.scrollTo({ top: 0, behavior: 'smooth' });
    };

    const handleClearSelection = () => {
        setSelectedRecord(null);
    };

    return (
        <Layout>
            <div className="space-y-6">
                <EntryForm
                    selectedRecord={selectedRecord}
                    onSaveSuccess={handleSaveSuccess}
                    onClearSelection={handleClearSelection}
                />
                <HistoryTable
                    onRowClick={handleRowClick}
                    refreshTrigger={refreshTrigger}
                />
            </div>
        </Layout>
    );
};

export default EntryPage;
