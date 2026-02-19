import React, { useState, useEffect } from 'react';
import Layout from '../layout/Layout';
import axios from 'axios';
import { Download } from 'lucide-react';

const ReportsPage = () => {
    const [priority, setPriority] = useState('');
    const [status, setStatus] = useState('');
    const [month, setMonth] = useState('');
    const [year, setYear] = useState('');
    const [assignedTo, setAssignedTo] = useState('');
    const [issueCategory, setIssueCategory] = useState('');
    const [downloading, setDownloading] = useState(false);
    const [reportData, setReportData] = useState([]);
    const [summaryData, setSummaryData] = useState([]); // Separate data for the summary table

    // Dynamic Filter Options
    const [options, setOptions] = useState([]);

    useEffect(() => {
        const fetchOptions = async () => {
            try {
                const res = await axios.get('/api/dropdown-options/');
                setOptions(res.data);
            } catch (error) {
                console.error("Failed to load options", error);
            }
        };
        fetchOptions();
    }, []);

    useEffect(() => {
        const fetchData = async () => {
            try {
                // 1. Fetch Main Report Data (Respects ALL filters)
                const mainParams = { getattr: 10000 }; // Ensure high limit
                if (priority) mainParams.priority = priority;
                if (status) mainParams.status = status;
                if (month) mainParams.month = month;
                if (year) mainParams.year = year;
                if (assignedTo) mainParams.assigned_to = assignedTo;
                if (issueCategory) mainParams.issue_category = issueCategory;
                mainParams.limit = 10000; // Explicitly set limit

                const mainRes = await axios.get('/api/call-records/', { params: mainParams });
                setReportData(mainRes.data);

                // 2. Fetch Summary Data (Ignores Status & Priority to show full totals)
                const summaryParams = { limit: 10000 }; // Ensure high limit
                // Exclude priority and status
                if (month) summaryParams.month = month;
                if (year) summaryParams.year = year;
                if (assignedTo) summaryParams.assigned_to = assignedTo;
                if (issueCategory) summaryParams.issue_category = issueCategory;

                const summaryRes = await axios.get('/api/call-records/', { params: summaryParams });
                setSummaryData(summaryRes.data);

            } catch (error) {
                console.error("Error fetching data", error);
            }
        };

        fetchData();
    }, [priority, status, month, year, assignedTo, issueCategory]);

    const handleExport = async () => {
        setDownloading(true);
        try {
            const params = {};
            if (priority) params.priority = priority;
            if (status) params.status = status;
            if (month) params.month = month;
            if (year) params.year = year;
            if (assignedTo) params.assigned_to = assignedTo;
            if (issueCategory) params.issue_category = issueCategory;

            const response = await axios.get('/api/export/excel', {
                params,
                responseType: 'blob', // Important
            });

            // Create download link
            const url = window.URL.createObjectURL(new Blob([response.data]));
            const link = document.createElement('a');
            link.href = url;
            link.setAttribute('download', 'CallRecords_Report.xlsx');
            document.body.appendChild(link);
            link.click();
            link.remove();
        } catch (error) {
            console.error("Export failed", error);
            alert("Export failed");
        }
        setDownloading(false);
    };

    // Derived lists for filters
    const issueCategoryOptions = options.filter(o => o.category === "Issue Category");

    return (
        <Layout>
            <div className="space-y-6">
                <h2 className="text-2xl font-bold text-gray-800">Reports Generation</h2>

                <div className="bg-white p-6 rounded shadow border-t-4 border-[#003366]">
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
                        {/* ... (other filters) ... */}
                        <div>
                            <label className="block text-sm font-medium text-gray-700">Filter by Priority</label>
                            <select
                                className="mt-1 block w-full border rounded p-2"
                                value={priority}
                                onChange={e => setPriority(e.target.value)}
                            >
                                <option value="">All Priorities</option>
                                <option value="High">High</option>
                                <option value="Medium">Medium</option>
                                <option value="Low">Low</option>
                            </select>
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-gray-700">Filter by Status</label>
                            <select
                                className="mt-1 block w-full border rounded p-2"
                                value={status}
                                onChange={e => setStatus(e.target.value)}
                            >
                                <option value="">All Statuses</option>
                                <option value="Open">Open</option>
                                <option value="Pending">Pending</option>
                                <option value="In-Progress">In-Progress</option>
                                <option value="Closed">Closed</option>
                            </select>
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-gray-700">Filter by Assigned To</label>
                            <select
                                className="mt-1 block w-full border rounded p-2"
                                value={assignedTo}
                                onChange={e => setAssignedTo(e.target.value)}
                            >
                                <option value="">All Assignees</option>
                                <option value="Unassigned">Unassigned</option>
                                <option value="Prasad">Prasad</option>
                                <option value="Nasir">Nasir</option>
                                <option value="Nagib">Nagib</option>
                                <option value="Saiful">Saiful</option>
                                <option value="Melvin">Melvin</option>
                            </select>
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-gray-700">Filter by Month</label>
                            <select
                                className="mt-1 block w-full border rounded p-2"
                                value={month}
                                onChange={e => setMonth(e.target.value)}
                            >
                                <option value="">All Months</option>
                                {Array.from({ length: 12 }, (_, i) => (
                                    <option key={i + 1} value={i + 1}>{new Date(0, i).toLocaleString('default', { month: 'long' })}</option>
                                ))}
                            </select>
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-gray-700">Filter by Year</label>
                            <select
                                className="mt-1 block w-full border rounded p-2"
                                value={year}
                                onChange={e => setYear(e.target.value)}
                            >
                                <option value="">All Years</option>
                                {[2024, 2025, 2026, 2027].map(y => (
                                    <option key={y} value={y}>{y}</option>
                                ))}
                            </select>
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-gray-700">Filter by Issue Category</label>
                            <select
                                className="mt-1 block w-full border rounded p-2"
                                value={issueCategory}
                                onChange={e => setIssueCategory(e.target.value)}
                            >
                                <option value="">All Categories</option>
                                {issueCategoryOptions.map(opt => (
                                    <option key={opt.id} value={opt.value}>{opt.value}</option>
                                ))}
                            </select>
                        </div>
                    </div>

                    <div className="flex justify-end">
                        <button
                            onClick={handleExport}
                            disabled={downloading}
                            className="bg-green-600 text-white px-6 py-3 rounded hover:bg-green-700 flex items-center shadow-lg disabled:opacity-50"
                        >
                            <Download className="w-5 h-5 mr-2" />
                            {downloading ? 'Generating...' : 'Export to Excel'}
                        </button>
                    </div>
                </div>

                {/* Monthly L1 & L2 Report Table */}
                <div className="bg-white p-6 rounded shadow border-t-4 border-[#003366]">
                    <h3 className="text-xl font-bold mb-4 text-[#003366]">Monthly L1 & L2 Cases</h3>

                    <div className="overflow-x-auto mb-6">
                        <table className="min-w-full border-collapse border border-gray-300">
                            <thead>
                                <tr className="bg-[#4472C4] text-white">
                                    <th className="border border-gray-300 px-4 py-2 text-left">Issues</th>
                                    <th className="border border-gray-300 px-4 py-2 text-center">Total Tickets Raised</th>
                                    <th className="border border-gray-300 px-4 py-2 text-center">Closed At L1</th>
                                    <th className="border border-gray-300 px-4 py-2 text-center">Escalated to L2</th>
                                    <th className="border border-gray-300 px-4 py-2 text-center">Pending Resolution</th>
                                </tr>
                            </thead>
                            <tbody>
                                {(() => {
                                    // Dynamic Summary based on actual data
                                    const summary = {};
                                    const grandTotal = { total: 0, l1: 0, l2: 0, pending: 0 };

                                    reportData.forEach(ticket => {
                                        const cat = ticket.issue_category || "Uncategorized";

                                        if (!summary[cat]) {
                                            summary[cat] = { total: 0, l1: 0, l2: 0, pending: 0 };
                                        }

                                        summary[cat].total++;
                                        grandTotal.total++;

                                        const isClosed = ticket.status === "Closed";
                                        // Determine L1 vs L2 based on category name suffix
                                        const isL2 = cat.includes("(L2)");
                                        const isL1 = cat.includes("(L1)") || !isL2; // Default to L1 if not explicitly L2

                                        if (isClosed) {
                                            if (isL2) {
                                                summary[cat].l2++;
                                                grandTotal.l2++;
                                            } else {
                                                summary[cat].l1++;
                                                grandTotal.l1++;
                                            }
                                        } else {
                                            summary[cat].pending++;
                                            grandTotal.pending++;
                                        }
                                    });

                                    // Sort categories alphabetically
                                    const sortedCategories = Object.keys(summary).sort();

                                    const renderRow = (label, data) => (
                                        <tr key={label} className="hover:bg-gray-50">
                                            <td className="border border-gray-300 px-4 py-2 font-medium">{label}</td>
                                            <td className="border border-gray-300 px-4 py-2 text-center">{data.total}</td>
                                            <td className="border border-gray-300 px-4 py-2 text-center">{data.l1}</td>
                                            <td className="border border-gray-300 px-4 py-2 text-center">{data.l2}</td>
                                            <td className="border border-gray-300 px-4 py-2 text-center">{data.pending}</td>
                                        </tr>
                                    );

                                    return (
                                        <>
                                            {sortedCategories.map(key => renderRow(key, summary[key]))}
                                            <tr className="bg-gray-100 font-bold border-t-2 border-gray-400">
                                                <td className="border border-gray-300 px-4 py-2">TOTAL</td>
                                                <td className="border border-gray-300 px-4 py-2 text-center">{grandTotal.total}</td>
                                                <td className="border border-gray-300 px-4 py-2 text-center">{grandTotal.l1}</td>
                                                <td className="border border-gray-300 px-4 py-2 text-center">{grandTotal.l2}</td>
                                                <td className="border border-gray-300 px-4 py-2 text-center">{grandTotal.pending}</td>
                                            </tr>
                                        </>
                                    );
                                })()}
                            </tbody>
                        </table>
                    </div>

                    <div>
                        <label className="block text-sm font-bold text-gray-700 mb-2">Cases to highlight:</label>
                        <textarea
                            className="w-full border border-gray-300 rounded p-3 focus:ring-2 focus:ring-[#003366] outline-none"
                            rows="3"
                            placeholder="Enter any specific cases or notes here..."
                        />
                    </div>
                </div>

                {/* Data Table */}
                <div className="bg-white rounded shadow overflow-hidden">
                    {/* ... table content ... */}
                    <div className="overflow-x-auto">
                        <table className="min-w-full divide-y divide-gray-200">
                            {/* ... table header ... */}
                            <thead className="bg-[#003366] text-white">
                                <tr>
                                    <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider">ID</th>
                                    <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider">Date</th>
                                    <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider">Description</th>
                                    <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider">Priority</th>
                                    <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider">Status</th>
                                    <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider">Category</th>
                                    <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider">Reported By</th>
                                    <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider">Assigned To</th>
                                </tr>
                            </thead>
                            <tbody className="bg-white divide-y divide-gray-200">
                                {reportData.length === 0 ? (
                                    <tr>
                                        <td colSpan="8" className="px-6 py-4 text-center text-gray-500">No records found matching filters.</td>
                                    </tr>
                                ) : (
                                    reportData.map((record) => (
                                        <tr key={record.id} className="hover:bg-gray-50">
                                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">#{record.id}</td>
                                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                                {record.date_identified ? new Date(record.date_identified).toLocaleDateString('en-GB') : '-'}
                                            </td>
                                            <td className="px-6 py-4 text-sm text-gray-900 truncate max-w-xs" title={record.description}>{record.description}</td>
                                            <td className="px-6 py-4 whitespace-nowrap">
                                                <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full 
                                                    ${record.priority === 'High' ? 'bg-red-100 text-red-800' :
                                                        record.priority === 'Medium' ? 'bg-yellow-100 text-yellow-800' :
                                                            'bg-green-100 text-green-800'}`}>
                                                    {record.priority}
                                                </span>
                                            </td>
                                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{record.status}</td>
                                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{record.issue_category}</td>
                                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{record.reported_by}</td>
                                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{record.assigned_to || '-'}</td>
                                        </tr>
                                    ))
                                )}
                            </tbody>
                        </table>
                    </div>
                    <div className="p-4 bg-gray-50 border-t text-sm text-gray-600">
                        Showing {reportData.length} records
                    </div>
                </div>
            </div>
        </Layout>
    );
};

export default ReportsPage;
