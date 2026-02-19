import React, { useState, useEffect } from 'react';
import Layout from '../layout/Layout';
import axios from 'axios';
import { Plus, Edit2, Save, X, Trash2 } from 'lucide-react';

const ConfigPage = () => {
    // Import State
    const [file, setFile] = useState(null);
    const [uploading, setUploading] = useState(false);
    const [message, setMessage] = useState('');

    // Config Management State
    const [options, setOptions] = useState([]);
    const [loadingOptions, setLoadingOptions] = useState(true);
    const [editingId, setEditingId] = useState(null);
    const [editValue, setEditValue] = useState('');

    // New Item State
    const [newItemCategory, setNewItemCategory] = useState(''); // 'Issue Category' or 'Reported By'
    const [newItemValue, setNewItemValue] = useState('');

    useEffect(() => {
        fetchOptions();
    }, []);

    const fetchOptions = async () => {
        setLoadingOptions(true);
        try {
            const res = await axios.get('/api/dropdown-options/');
            setOptions(res.data);
        } catch (error) {
            console.error("Failed to load options", error);
        }
        setLoadingOptions(false);
    };

    // --- Import Handlers ---
    const handleFileChange = (e) => {
        setFile(e.target.files[0]);
        setMessage('');
    };

    const handleUpload = async () => {
        if (!file) return;

        const formData = new FormData();
        formData.append('file', file);

        setUploading(true);
        try {
            const res = await axios.post('/api/import/csv', formData, {
                headers: { 'Content-Type': 'multipart/form-data' },
            });
            setMessage(res.data.message);
            setFile(null);
        } catch (error) {
            console.error(error);
            setMessage(`Upload failed: ${error.response?.data?.detail || error.message}`);
        }
        setUploading(false);
    };

    // --- Option Management Handlers ---
    const handleStartEdit = (option) => {
        setEditingId(option.id);
        setEditValue(option.value);
    };

    const handleCancelEdit = () => {
        setEditingId(null);
        setEditValue('');
    };

    const handleSaveEdit = async (option) => {
        try {
            // Optimistic update or wait? Wait is safer.
            await axios.put(`/api/dropdown-options/${option.id}`, {
                ...option, // Keep other fields like category/label
                value: editValue,
                label: editValue
            });
            setEditingId(null);
            fetchOptions(); // Refresh to ensure sync
        } catch (error) {
            console.error("Failed to update option", error);
            alert("Failed to update option");
        }
    };

    const handleAddItem = async (category) => {
        if (!newItemValue.trim()) return;
        try {
            await axios.post('/api/dropdown-options/', {
                category: category,
                value: newItemValue,
                label: newItemValue,
                is_active: true
            });
            setNewItemValue('');
            setNewItemCategory(''); // Close input or keep specific one?
            fetchOptions();
        } catch (error) {
            console.error("Failed to add option", error);
            alert("Failed to add option");
        }
    };

    const handleDelete = async (option) => {
        if (!window.confirm(`Are you sure you want to delete "${option.value}"?`)) return;
        try {
            await axios.delete(`/api/dropdown-options/${option.id}`);
            fetchOptions();
        } catch (error) {
            console.error("Failed to delete option", error);
            alert("Failed to delete option");
        }
    };

    // Filtered Lists
    const issueCategories = options.filter(o => o.category === "Issue Category");
    const reporters = options.filter(o => o.category === "Reported By");

    const renderSection = (title, items, categoryName) => (
        <div className="bg-white p-6 rounded shadow border-t-4 border-[#003366] mb-6">
            <h3 className="text-lg font-bold mb-4 text-gray-800 flex justify-between items-center">
                {title}
                <span className="text-xs font-normal text-gray-500 bg-gray-100 px-2 py-1 rounded">
                    {items.length} items
                </span>
            </h3>

            <div className="space-y-2 mb-4 max-h-60 overflow-y-auto pr-2">
                {items.map(item => (
                    <div key={item.id} className="flex items-center justify-between p-2 hover:bg-gray-50 rounded border border-transparent hover:border-gray-200 group">
                        {editingId === item.id ? (
                            <div className="flex items-center flex-1 space-x-2">
                                <input
                                    type="text"
                                    value={editValue}
                                    onChange={(e) => setEditValue(e.target.value)}
                                    className="border rounded px-2 py-1 flex-1 text-sm focus:ring-2 focus:ring-blue-500 outline-none"
                                />
                                <button onClick={() => handleSaveEdit(item)} className="text-green-600 hover:text-green-800 p-1">
                                    <Save className="w-4 h-4" />
                                </button>
                                <button onClick={handleCancelEdit} className="text-gray-500 hover:text-gray-700 p-1">
                                    <X className="w-4 h-4" />
                                </button>
                            </div>
                        ) : (
                            <>
                                <span className="text-sm text-gray-700 font-medium">{item.value}</span>
                                <div className="flex items-center opacity-0 group-hover:opacity-100 transition-opacity">
                                    <button
                                        onClick={() => handleStartEdit(item)}
                                        className="text-blue-600 hover:text-blue-800 p-1 hover:bg-blue-50 rounded mr-1"
                                        title="Edit (Updates all historical records)"
                                    >
                                        <Edit2 className="w-3 h-3" />
                                    </button>
                                    <button
                                        onClick={() => handleDelete(item)}
                                        className="text-red-500 hover:text-red-700 p-1 hover:bg-red-50 rounded"
                                        title="Delete"
                                    >
                                        <Trash2 className="w-3 h-3" />
                                    </button>
                                </div>
                            </>
                        )}
                    </div>
                ))}
            </div>

            {/* Add New */}
            <div className="flex items-center space-x-2 mt-4 pt-4 border-t">
                <input
                    type="text"
                    placeholder={`Add new ${title.toLowerCase()}`}
                    value={newItemCategory === categoryName ? newItemValue : ''}
                    onChange={(e) => {
                        setNewItemCategory(categoryName);
                        setNewItemValue(e.target.value);
                    }}
                    onKeyDown={(e) => {
                        if (e.key === 'Enter') handleAddItem(categoryName);
                    }}
                    className="border rounded px-3 py-2 flex-1 text-sm focus:ring-2 focus:ring-blue-500 outline-none"
                />
                <button
                    onClick={() => handleAddItem(categoryName)}
                    disabled={newItemCategory !== categoryName || !newItemValue.trim()}
                    className="bg-[#003366] text-white px-3 py-2 rounded hover:bg-[#002244] disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                    <Plus className="w-4 h-4" />
                </button>
            </div>
            <p className="text-xs text-gray-400 mt-2">
                * Editing a value will automatically update all historical records.
            </p>
        </div>
    );

    return (
        <Layout>
            <div className="space-y-8 max-w-4xl mx-auto pb-10">
                <div className="flex justify-between items-center">
                    <h2 className="text-2xl font-bold text-gray-800">System Configuration</h2>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    {renderSection("Issue Categories", issueCategories, "Issue Category")}
                    {renderSection("Reported By List", reporters, "Reported By")}
                </div>

                {/* Import Section */}
                <div className="bg-white p-6 rounded shadow border-t-4 border-green-600">
                    <h3 className="text-lg font-bold mb-4 text-gray-800">Import Historical Data</h3>
                    <div className="mb-4">
                        <p className="text-sm text-gray-600 mb-2">
                            Upload a CSV file to bulk import call records.
                        </p>
                        <input
                            type="file"
                            accept=".csv"
                            onChange={handleFileChange}
                            className="block w-full text-sm text-gray-500
                                file:mr-4 file:py-2 file:px-4
                                file:rounded-full file:border-0
                                file:text-sm file:font-semibold
                                file:bg-green-50 file:text-green-700
                                hover:file:bg-green-100"
                        />
                    </div>
                    <button
                        onClick={handleUpload}
                        disabled={uploading || !file}
                        className="bg-green-600 text-white px-4 py-2 rounded hover:bg-green-700 disabled:opacity-50"
                    >
                        {uploading ? 'Uploading...' : 'Import CSV'}
                    </button>
                    {message && (
                        <p className={`mt-2 text-sm ${message.includes('Success') ? 'text-green-600' : 'text-red-600'}`}>
                            {message}
                        </p>
                    )}
                </div>
            </div>
        </Layout>
    );
};

export default ConfigPage;
