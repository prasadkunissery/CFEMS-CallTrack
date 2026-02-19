import React, { useEffect, useState } from 'react';
import { useForm } from 'react-hook-form';
import { Save, Plus, Edit } from 'lucide-react';
import axios from 'axios';

const EntryForm = ({ selectedRecord, onSaveSuccess, onClearSelection }) => {
    const { register, handleSubmit, reset, setValue, watch, formState: { errors } } = useForm();
    const [dropdowns, setDropdowns] = useState({
        priorities: [],
        statuses: [],
        categories: [],
        assignees: []
    });
    const [selectedFile, setSelectedFile] = useState(null);
    const [uploading, setUploading] = useState(false);

    const priority = watch('priority');
    const status = watch('status');

    useEffect(() => {
        // Fetch dropdown options
        const fetchOptions = async () => {
            try {
                const res = await axios.get('/api/dropdown-options/');
                const options = res.data;
                setDropdowns({
                    priorities: options.filter(o => o.category === 'Priority'),
                    statuses: options.filter(o => o.category === 'Status'),
                    categories: options.filter(o => o.category === 'Issue Category'),
                    assignees: options.filter(o => o.category === 'Reported By') // Renamed category
                });
            } catch (error) {
                console.error("Failed to fetch options", error);
            }
        };
        fetchOptions();
    }, []);

    const defaultValues = {
        date_identified: new Date().toISOString().split('T')[0],
        status: 'Open',
        priority: 'Medium',
        issue_category: '',
        description: '',
        impact: '',
        reported_by: '',
        assigned_to: '',
        close_date: '',
        user_affected: '',
        remarks: '',
        attachment_path: ''
    };

    useEffect(() => {
        if (selectedRecord) {
            reset(selectedRecord);
            setSelectedFile(null); // Reset file selection on record change
        } else {
            reset(defaultValues);
            setSelectedFile(null);
        }
    }, [selectedRecord, reset]);

    const handleFileChange = (e) => {
        if (e.target.files && e.target.files[0]) {
            setSelectedFile(e.target.files[0]);
        }
    };

    const onSubmit = async (data) => {
        try {
            setUploading(true);
            let attachmentPath = data.attachment_path;

            // Upload file if selected
            if (selectedFile) {
                const formData = new FormData();
                formData.append("file", selectedFile);

                const uploadRes = await axios.post('/api/upload-file/', formData, {
                    headers: {
                        'Content-Type': 'multipart/form-data'
                    }
                });
                attachmentPath = uploadRes.data.path;
            }

            // Clean up date fields
            const payload = { ...data, attachment_path: attachmentPath };
            if (!payload.close_date) payload.close_date = null;
            if (!payload.date_identified) payload.date_identified = null;

            if (selectedRecord && selectedRecord.id) {
                // Update
                await axios.put(`/api/call-records/${selectedRecord.id}`, payload);
            } else {
                // Create
                await axios.post('/api/call-records/', payload);
            }
            onSaveSuccess();
            reset(defaultValues);
            setSelectedFile(null);
            onClearSelection();
        } catch (error) {
            console.error("Error saving record", error);
            alert(`Error saving record: ${error.response?.data?.detail || error.message}`);
        } finally {
            setUploading(false);
        }
    };

    const handleAddNew = () => {
        reset(defaultValues);
        onClearSelection();
    };

    return (
        <div className="bg-white p-6 rounded-lg shadow-md mb-6 border-t-4 border-[#003366]">
            <div className="flex justify-between items-center mb-4">
                <h2 className="text-lg font-bold text-gray-800">Call Track Entry</h2>
                <div className="space-x-2">
                    <button
                        type="button"
                        onClick={handleAddNew}
                        className="bg-gray-200 text-gray-700 px-4 py-2 rounded hover:bg-gray-300 flex items-center inline-flex"
                    >
                        <Plus className="w-4 h-4 mr-2" /> Add New
                    </button>
                    <button
                        onClick={handleSubmit(onSubmit)}
                        disabled={uploading}
                        className="bg-[#003366] text-white px-6 py-2 rounded hover:bg-[#002244] flex items-center inline-flex shadow-lg disabled:opacity-50"
                    >
                        <Save className="w-4 h-4 mr-2" /> {uploading ? 'Saving...' : (selectedRecord ? 'Update' : 'Save')}
                    </button>
                </div>
            </div>

            <form onSubmit={handleSubmit(onSubmit)} className="grid grid-cols-1 md:grid-cols-4 gap-4">
                {/* Row 1 */}
                <div className="col-span-1">
                    <label className="block text-sm font-medium text-gray-700">Date Identified</label>
                    <input
                        type="date"
                        {...register('date_identified')}
                        className="mt-1 block w-full rounded border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm p-2 border"
                    />
                </div>

                <div className="col-span-1">
                    <label className="block text-sm font-medium text-gray-700">Priority</label>
                    <select
                        {...register('priority')}
                        className={`mt-1 block w-full rounded border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm p-2 border ${priority === 'High' ? 'text-red-600 font-bold bg-red-50' : ''}`}
                    >
                        <option value="">Select Priority</option>
                        {dropdowns.priorities.map(opt => (
                            <option key={opt.id} value={opt.value}>{opt.label}</option>
                        ))}
                    </select>
                </div>

                <div className="col-span-1">
                    <label className="block text-sm font-medium text-gray-700">Status</label>
                    <select
                        {...register('status')}
                        className={`mt-1 block w-full rounded border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm p-2 border ${status === 'Open' ? 'text-red-600 font-bold bg-red-50' :
                            status === 'Closed' ? 'text-green-600 font-bold bg-green-50' :
                                status === 'In-Progress' ? 'text-blue-600 font-bold bg-blue-50' : ''
                            }`}
                    >
                        <option value="">Select Status</option>
                        {dropdowns.statuses.map(opt => (
                            <option key={opt.id} value={opt.value}>{opt.label}</option>
                        ))}
                    </select>
                </div>

                <div className="col-span-1">
                    <label className="block text-sm font-medium text-gray-700">Issue Category</label>
                    <select
                        {...register('issue_category')}
                        className="mt-1 block w-full rounded border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm p-2 border"
                    >
                        <option value="">Select Category</option>
                        {dropdowns.categories.map(opt => (
                            <option key={opt.id} value={opt.value}>{opt.label}</option>
                        ))}
                    </select>
                </div>

                {/* Row 2 */}
                <div className="col-span-2">
                    <label className="block text-sm font-medium text-gray-700">Description</label>
                    <textarea
                        {...register('description')}
                        rows={3}
                        className="mt-1 block w-full rounded border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm p-2 border"
                    ></textarea>
                </div>
                <div className="col-span-2">
                    <label className="block text-sm font-medium text-gray-700">Impact</label>
                    <textarea
                        {...register('impact')}
                        rows={3}
                        className="mt-1 block w-full rounded border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm p-2 border"
                    ></textarea>
                </div>

                {/* Row 3 */}
                <div className="col-span-1">
                    <label className="block text-sm font-medium text-gray-700">Reported By</label>
                    <select
                        {...register('reported_by')}
                        className="mt-1 block w-full rounded border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm p-2 border"
                    >
                        <option value="">Select Reporter</option>
                        {dropdowns.assignees.map(opt => (
                            <option key={opt.id} value={opt.value}>{opt.label}</option>
                        ))}
                    </select>
                </div>
                <div className="col-span-1">
                    <label className="block text-sm font-medium text-gray-700">Assigned To</label>
                    <input
                        type="text"
                        {...register('assigned_to')}
                        className="mt-1 block w-full rounded border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm p-2 border"
                    />
                </div>
                <div className="col-span-1">
                    <label className="block text-sm font-medium text-gray-700">Close Date</label>
                    <input
                        type="date"
                        {...register('close_date')}
                        className="mt-1 block w-full rounded border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm p-2 border"
                    />
                </div>
                <div className="col-span-1">
                    <label className="block text-sm font-medium text-gray-700">User Affected</label>
                    <input
                        type="text"
                        {...register('user_affected')}
                        className="mt-1 block w-full rounded border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm p-2 border"
                    />
                </div>

                {/* Row 4 */}
                <div className="col-span-4">
                    <label className="block text-sm font-medium text-gray-700">Remarks</label>
                    <input
                        type="text"
                        {...register('remarks')}
                        className="mt-1 block w-full rounded border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm p-2 border"
                    />
                </div>

                {/* Row 5 - Attachments */}
                <div className="col-span-4">
                    <label className="block text-sm font-medium text-gray-700">Attachment</label>
                    <div className="flex items-center space-x-4 mt-1">
                        <input
                            type="file"
                            onChange={handleFileChange}
                            accept=".doc,.docx,.pdf,.jpg,.jpeg,.png"
                            className="block w-full text-sm text-gray-500
                                file:mr-4 file:py-2 file:px-4
                                file:rounded-full file:border-0
                                file:text-sm file:font-semibold
                                file:bg-[#003366] file:text-white
                                hover:file:bg-[#002244]"
                        />
                        {watch('attachment_path') && (
                            <a
                                href={`/api/${watch('attachment_path')}`}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="text-blue-600 hover:text-blue-800 underline text-sm"
                            >
                                View Current Attachment
                            </a>
                        )}
                    </div>
                </div>
            </form>
        </div>
    );
};

export default EntryForm;
