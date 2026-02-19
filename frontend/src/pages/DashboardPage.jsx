import React, { useEffect, useState } from 'react';
import Layout from '../layout/Layout';
import axios from 'axios';
import {
    BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
    PieChart, Pie, Cell, LineChart, Line
} from 'recharts';

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884d8', '#82ca9d'];

const DashboardPage = () => {
    const [stats, setStats] = useState(null);
    const [trends, setTrends] = useState([]);

    // Filters
    const [month, setMonth] = useState('');
    const [year, setYear] = useState('');

    useEffect(() => {
        const fetchStats = async () => {
            try {
                const params = {};
                if (month) params.month = month;
                if (year) params.year = year;

                const [statsRes, trendsRes] = await Promise.all([
                    axios.get('/api/dashboard/stats', { params }),
                    axios.get('/api/dashboard/trends', { params }) // Trends usually show historical data, maybe don't filter trends by single month? Or should we? Usually trends show a range. Let's keep trends unfiltered for context, or filter? User asked for dashboard filter. Typically dashboards filter the "point-in-time" stats.
                ]);
                setStats(statsRes.data);
                setTrends(trendsRes.data);
            } catch (error) {
                console.error("Error loading dashboard data", error);
            }
        };
        fetchStats();
    }, [month, year]);

    if (!stats) return <Layout><div className="p-10">Loading Dashboard...</div></Layout>;

    return (
        <Layout>
            <div className="space-y-6">
                <div className="flex flex-col md:flex-row justify-between items-center">
                    <h2 className="text-2xl font-bold text-gray-800">Support Dashboard</h2>

                    {/* Filters */}
                    <div className="flex space-x-4 mt-4 md:mt-0">
                        <select
                            className="border rounded p-2"
                            value={month}
                            onChange={e => setMonth(e.target.value)}
                        >
                            <option value="">All Months</option>
                            {Array.from({ length: 12 }, (_, i) => i + 1).map(m => (
                                <option key={m} value={m}>{new Date(0, m - 1).toLocaleString('default', { month: 'long' })}</option>
                            ))}
                        </select>
                        <select
                            className="border rounded p-2"
                            value={year}
                            onChange={e => setYear(e.target.value)}
                        >
                            <option value="">All Years</option>
                            <option value="2024">2024</option>
                            <option value="2025">2025</option>
                            <option value="2026">2026</option>
                        </select>
                    </div>
                </div>

                {/* Summary Cards */}
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-12">
                    <div className="flex shadow-md rounded overflow-hidden">
                        <div className="bg-red-600 text-white font-bold p-4 flex items-center justify-center w-32">
                            Open
                        </div>
                        <div className="bg-white flex-1 p-4 flex items-center text-2xl font-bold text-red-600">
                            {stats.by_status.find(s => s.name === 'Open')?.value || 0}
                        </div>
                    </div>

                    <div className="flex shadow-md rounded overflow-hidden">
                        <div className="bg-blue-600 text-white font-bold p-4 flex items-center justify-center w-32">
                            In-Progress
                        </div>
                        <div className="bg-white flex-1 p-4 flex items-center text-2xl font-bold text-blue-600">
                            {stats.by_status.find(s => s.name === 'In-Progress')?.value || 0}
                        </div>
                    </div>

                    <div className="flex shadow-md rounded overflow-hidden">
                        <div className="bg-green-600 text-white font-bold p-4 flex items-center justify-center w-32">
                            Closed
                        </div>
                        <div className="bg-white flex-1 p-4 flex items-center text-2xl font-bold text-green-600">
                            {stats.by_status.find(s => s.name === 'Closed')?.value || 0}
                        </div>
                    </div>

                    <div className="flex shadow-md rounded overflow-hidden">
                        <div className="bg-gray-800 text-white font-bold p-4 flex items-center justify-center w-32">
                            Total
                        </div>
                        <div className="bg-white flex-1 p-4 flex items-center text-2xl font-bold text-gray-800">
                            {stats.total_tickets}
                        </div>
                    </div>
                </div>

                {/* Charts Row 1 */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="bg-white p-4 rounded shadow">
                        <h3 className="text-lg font-semibold mb-4">Monthly Trend</h3>
                        <div className="h-64">
                            <ResponsiveContainer width="100%" height="100%">
                                <LineChart data={trends}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis
                                        dataKey="month"
                                        tickFormatter={(str) => {
                                            if (!str) return '';
                                            const [year, month] = str.split('-');
                                            const date = new Date(parseInt(year), parseInt(month) - 1);
                                            return date.toLocaleString('default', { month: 'short', year: 'numeric' }).replace(' ', '-');
                                        }}
                                    />
                                    <YAxis />
                                    <Tooltip
                                        labelFormatter={(str) => {
                                            if (!str) return '';
                                            const [year, month] = str.split('-');
                                            const date = new Date(parseInt(year), parseInt(month) - 1);
                                            return date.toLocaleString('default', { month: 'short', year: 'numeric' }).replace(' ', '-');
                                        }}
                                    />
                                    <Legend />
                                    <Line type="monotone" dataKey="tickets" stroke="#ff7300" name="Total Tickets" />
                                </LineChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                    <div className="bg-white p-4 rounded shadow">
                        <h3 className="text-lg font-semibold mb-4">Support Tier Trends (L1/L2)</h3>
                        <div className="h-64">
                            <ResponsiveContainer width="100%" height="100%">
                                <LineChart data={trends}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis
                                        dataKey="month"
                                        tickFormatter={(str) => {
                                            if (!str) return '';
                                            const [year, month] = str.split('-');
                                            const date = new Date(parseInt(year), parseInt(month) - 1);
                                            return date.toLocaleString('default', { month: 'short', year: 'numeric' }).replace(' ', '-');
                                        }}
                                    />
                                    <YAxis />
                                    <Tooltip
                                        labelFormatter={(str) => {
                                            if (!str) return '';
                                            const [year, month] = str.split('-');
                                            const date = new Date(parseInt(year), parseInt(month) - 1);
                                            return date.toLocaleString('default', { month: 'short', year: 'numeric' }).replace(' ', '-');
                                        }}
                                    />
                                    <Legend />
                                    <Line type="monotone" dataKey="l1" stroke="#8884d8" name="L1 Issues" />
                                    <Line type="monotone" dataKey="l2" stroke="#ff7300" name="L2 Issues" />
                                </LineChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                </div>

                {/* Charts Row 2 */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="bg-white p-4 rounded shadow">
                        <h3 className="text-lg font-semibold mb-4">Assigned-To Workload</h3>
                        <div className="h-80">
                            <ResponsiveContainer width="100%" height="100%">
                                <BarChart data={stats.real_assigned_workload} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis dataKey="name" />
                                    <YAxis allowDecimals={false} />
                                    <Tooltip />
                                    <Legend />
                                    <Bar dataKey="value" fill="#000000" name="Tickets" />
                                </BarChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                    <div className="bg-white p-4 rounded shadow">
                        <h3 className="text-lg font-semibold mb-4">Reported By</h3>
                        <div className="h-[500px]">
                            <ResponsiveContainer width="100%" height="100%">
                                <BarChart layout="vertical" data={stats.assigned_workload} margin={{ left: 40 }}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis type="number" />
                                    <YAxis dataKey="name" type="category" width={100} interval={0} fontSize={12} />
                                    <Tooltip />
                                    <Bar dataKey="value" fill="#8884d8" name="Tickets" />
                                </BarChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                </div>

                {/* Charts Row 3 - Monthly Trend & Assigned-To Workload */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="bg-white p-4 rounded shadow">
                        <h3 className="text-lg font-semibold mb-4">Tickets by Priority</h3>
                        <div className="h-80">
                            <ResponsiveContainer width="100%" height="100%">
                                <PieChart>
                                    <Pie
                                        data={stats.by_priority}
                                        cx="50%"
                                        cy="50%"
                                        labelLine={false}
                                        label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                                        outerRadius={80}
                                        fill="#8884d8"
                                        dataKey="value"
                                    >
                                        {stats.by_priority.map((entry, index) => (
                                            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                        ))}
                                    </Pie>
                                    <Tooltip />
                                </PieChart>
                            </ResponsiveContainer>
                        </div>
                    </div>

                    <div className="bg-white p-4 rounded shadow">
                        <h3 className="text-lg font-semibold mb-4">Tickets by Status</h3>
                        <div className="h-80">
                            <ResponsiveContainer width="100%" height="100%">
                                <BarChart data={stats.by_status}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis dataKey="name" />
                                    <YAxis />
                                    <Tooltip />
                                    <Legend />
                                    <Bar dataKey="value" name="Tickets">
                                        {stats.by_status.map((entry, index) => (
                                            <Cell key={`cell-${index}`} fill={entry.name === 'Open' ? '#FF0000' : '#82ca9d'} />
                                        ))}
                                    </Bar>
                                </BarChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                </div>
            </div>
        </Layout>
    );
};

export default DashboardPage;
