import React, { useState, useEffect } from 'react';
import axios from 'axios';
import {
    createColumnHelper,
    flexRender,
    getCoreRowModel,
    useReactTable,
    getPaginationRowModel,
    getSortedRowModel
} from '@tanstack/react-table';

const columnHelper = createColumnHelper();

const HistoryTable = ({ onRowClick, refreshTrigger }) => {
    const [data, setData] = useState([]);
    const [loading, setLoading] = useState(true);

    // Filters
    const [filterPriority, setFilterPriority] = useState('');
    const [filterStatus, setFilterStatus] = useState('');
    const [filterMonth, setFilterMonth] = useState('');
    const [filterYear, setFilterYear] = useState('');
    const [filterAssignedTo, setFilterAssignedTo] = useState('');

    useEffect(() => {
        const fetchData = async () => {
            setLoading(true);
            try {
                const params = {};
                if (filterPriority) params.priority = filterPriority;
                if (filterStatus) params.status = filterStatus;
                if (filterMonth) params.month = filterMonth;
                if (filterYear) params.year = filterYear;
                if (filterAssignedTo) params.assigned_to = filterAssignedTo;

                const res = await axios.get('/api/call-records/', { params });
                setData(res.data);
            } catch (error) {
                console.error("Error fetching data", error);
            }
            setLoading(false);
        };
        fetchData();
    }, [refreshTrigger, filterPriority, filterStatus, filterMonth, filterYear, filterAssignedTo]);

    const columns = [
        columnHelper.accessor('id', {
            header: 'ID',
            cell: info => info.getValue(),
            size: 50,
        }),
        columnHelper.accessor('date_identified', {
            header: 'Date Identified',
            cell: info => {
                const val = info.getValue();
                return val ? new Date(val).toLocaleDateString('en-GB') : '-';
            },
        }),
        columnHelper.accessor('description', {
            header: 'Description',
            cell: info => <span className="truncate block max-w-[150px]" title={info.getValue()}>{info.getValue()}</span>,
        }),
        columnHelper.accessor('priority', {
            header: 'Priority',
            cell: info => {
                const val = info.getValue();
                return (
                    <span className={`px-2 py-1 rounded text-xs font-bold ${val === 'High' ? 'bg-red-100 text-red-800' :
                        val === 'Medium' ? 'bg-yellow-100 text-yellow-800' :
                            'bg-green-100 text-green-800'
                        }`}>
                        {val}
                    </span>
                );
            },
        }),
        columnHelper.accessor('status', {
            header: 'Status',
            cell: info => {
                const val = info.getValue();
                return (
                    <span className={`px-2 py-1 rounded text-xs font-bold ${val === 'Open' ? 'bg-red-100 text-red-800' :
                        val === 'In-Progress' ? 'bg-blue-100 text-blue-800' :
                            val === 'Closed' ? 'bg-green-100 text-green-800' :
                                'bg-gray-100 text-gray-800'
                        }`}>
                        {val}
                    </span>
                );
            },
        }),
        columnHelper.accessor('issue_category', {
            header: 'Category',
        }),
        columnHelper.accessor('assigned_to', {
            header: 'Assigned To',
        }),
        columnHelper.accessor('reported_by', {
            header: 'Reported By',
        }),
        columnHelper.accessor('close_date', {
            header: 'Close Date',
        }),
    ];

    const table = useReactTable({
        data,
        columns,
        getCoreRowModel: getCoreRowModel(),
        getPaginationRowModel: getPaginationRowModel(),
        getSortedRowModel: getSortedRowModel(),
    });

    return (
        <div className="bg-white p-6 rounded-lg shadow-md border-t-4 border-[#003366]">
            <div className="flex justify-between items-center mb-4">
                <h2 className="text-lg font-bold text-gray-800">History Records</h2>
                <div className="flex space-x-2 flex-wrap gap-y-2">
                    <select
                        className="border rounded p-1 text-sm"
                        value={filterPriority}
                        onChange={e => setFilterPriority(e.target.value)}
                    >
                        <option value="">All Priorities</option>
                        <option value="High">High</option>
                        <option value="Medium">Medium</option>
                        <option value="Low">Low</option>
                    </select>
                    <select
                        className="border rounded p-1 text-sm"
                        value={filterStatus}
                        onChange={e => setFilterStatus(e.target.value)}
                    >
                        <option value="">All Statuses</option>
                        <option value="Open">Open</option>
                        <option value="Pending">Pending</option>
                        <option value="In-Progress">In-Progress</option>
                        <option value="Closed">Closed</option>
                    </select>
                    <select
                        className="border rounded p-1 text-sm"
                        value={filterAssignedTo}
                        onChange={e => setFilterAssignedTo(e.target.value)}
                    >
                        <option value="">All Assignees</option>
                        <option value="Unassigned">Unassigned</option>
                        <option value="Prasad">Prasad</option>
                        <option value="Nasir">Nasir</option>
                        <option value="Nagib">Nagib</option>
                        <option value="Saiful">Saiful</option>
                        <option value="Melvin">Melvin</option>
                    </select>
                    <select
                        className="border rounded p-1 text-sm"
                        value={filterMonth}
                        onChange={e => setFilterMonth(e.target.value)}
                    >
                        <option value="">All Months</option>
                        {Array.from({ length: 12 }, (_, i) => (
                            <option key={i + 1} value={i + 1}>{new Date(0, i).toLocaleString('default', { month: 'long' })}</option>
                        ))}
                    </select>
                    <select
                        className="border rounded p-1 text-sm"
                        value={filterYear}
                        onChange={e => setFilterYear(e.target.value)}
                    >
                        <option value="">All Years</option>
                        {[2024, 2025, 2026, 2027].map(y => (
                            <option key={y} value={y}>{y}</option>
                        ))}
                    </select>
                </div>
            </div>

            <div className="overflow-x-auto rounded-lg shadow">
                <table className="min-w-full divide-y divide-gray-200">
                    <thead className="bg-[#003366]">
                        {table.getHeaderGroups().map(headerGroup => (
                            <tr key={headerGroup.id}>
                                {headerGroup.headers.map(header => (
                                    <th
                                        key={header.id}
                                        className="px-6 py-3 text-left text-xs font-medium text-white uppercase tracking-wider"
                                    >
                                        {flexRender(header.column.columnDef.header, header.getContext())}
                                    </th>
                                ))}
                            </tr>
                        ))}
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                        {table.getRowModel().rows.map(row => (
                            <tr
                                key={row.id}
                                className="hover:bg-blue-50 cursor-pointer transition-colors"
                                onClick={() => onRowClick(row.original)}
                            >
                                {row.getVisibleCells().map(cell => (
                                    <td key={cell.id} className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                                        {flexRender(cell.column.columnDef.cell, cell.getContext())}
                                    </td>
                                ))}
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>

            {/* Pagination Controls */}
            <div className="flex items-center justify-between mt-4">
                <div className="flex gap-2">
                    <button
                        className="border rounded p-1 px-3 disabled:opacity-50"
                        onClick={() => table.previousPage()}
                        disabled={!table.getCanPreviousPage()}
                    >
                        {'<'}
                    </button>
                    <button
                        className="border rounded p-1 px-3 disabled:opacity-50"
                        onClick={() => table.nextPage()}
                        disabled={!table.getCanNextPage()}
                    >
                        {'>'}
                    </button>
                </div>
                <span className="flex items-center gap-1 text-sm text-gray-600">
                    <div>Page</div>
                    <strong>
                        {table.getState().pagination.pageIndex + 1} of {table.getPageCount()}
                    </strong>
                </span>
            </div>
        </div>
    );
};

export default HistoryTable;
