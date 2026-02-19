import React from 'react';
import { NavLink } from 'react-router-dom';
import { LayoutDashboard, FileText, ClipboardList, Settings, Menu } from 'lucide-react';

const Layout = ({ children }) => {
    return (
        <div className="flex h-screen bg-gray-100">
            {/* Sidebar */}
            <aside className="w-64 bg-[#003366] text-white flex flex-col">
                <div className="h-16 flex items-center justify-center border-b border-[#004c8c]">
                    <span className="text-xl font-bold tracking-wider">CFEMS</span>
                </div>

                <nav className="flex-1 py-6">
                    <ul className="space-y-2">
                        <li>
                            <NavLink
                                to="/"
                                className={({ isActive }) =>
                                    `flex items-center px-6 py-3 hover:bg-[#004c8c] transition-colors ${isActive ? 'bg-[#004c8c] border-l-4 border-white' : ''}`
                                }
                            >
                                <LayoutDashboard className="w-5 h-5 mr-3" />
                                Dashboard
                            </NavLink>
                        </li>
                        <li>
                            <NavLink
                                to="/entry"
                                className={({ isActive }) =>
                                    `flex items-center px-6 py-3 hover:bg-[#004c8c] transition-colors ${isActive ? 'bg-[#004c8c] border-l-4 border-white' : ''}`
                                }
                            >
                                <ClipboardList className="w-5 h-5 mr-3" />
                                Call Track Entry
                            </NavLink>
                        </li>
                        <li>
                            <NavLink
                                to="/reports"
                                className={({ isActive }) =>
                                    `flex items-center px-6 py-3 hover:bg-[#004c8c] transition-colors ${isActive ? 'bg-[#004c8c] border-l-4 border-white' : ''}`
                                }
                            >
                                <FileText className="w-5 h-5 mr-3" />
                                Reports
                            </NavLink>
                        </li>
                        {/* Added Configuration link for Admin */}
                        <li>
                            <NavLink
                                to="/config"
                                className={({ isActive }) =>
                                    `flex items-center px-6 py-3 hover:bg-[#004c8c] transition-colors ${isActive ? 'bg-[#004c8c] border-l-4 border-white' : ''}`
                                }
                            >
                                <Settings className="w-5 h-5 mr-3" />
                                Configuration
                            </NavLink>
                        </li>
                    </ul>
                </nav>

                <div className="p-4 border-t border-[#004c8c] text-xs text-center text-gray-400">
                    Call Tracking System © 2026
                </div>
            </aside>

            {/* Main Content */}
            <div className="flex-1 flex flex-col overflow-hidden">
                {/* Header */}
                <header className="h-16 bg-white shadow-sm flex items-center justify-between px-6 z-10">
                    <div className="flex items-center">
                        <img src="/cfems.jpg" alt="CFEMS Logo" className="h-10 mr-4" />
                        <div className="h-8 w-px bg-gray-300 mx-2"></div>
                        <img src="/sj.jpg" alt="SJ Logo" className="h-10 ml-2" />
                    </div>
                    <div className="flex items-center space-x-4">
                        <div className="text-right mr-4">
                            <h1 className="text-xl font-bold text-gray-800">CFEMS - Call Tracking System</h1>
                        </div>
                        <div className="text-right">
                            <p className="text-sm font-semibold text-gray-800">Admin User</p>
                            <p className="text-xs text-gray-500">System Administrator</p>
                        </div>
                    </div>
                </header>

                {/* Page Content */}
                <main className="flex-1 overflow-auto bg-gray-50 p-6">
                    {children}
                </main>
            </div>
        </div>
    );
};

export default Layout;
