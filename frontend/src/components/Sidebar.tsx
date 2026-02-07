import React from 'react';
import { NavLink } from 'react-router-dom';
import { Home, Play, FileText, Settings, PlusCircle } from 'lucide-react';

const Sidebar = () => {
    return (
        <aside className="w-64 bg-gray-900 text-white min-h-screen flex flex-col border-r border-gray-800">
            <div className="p-6 border-b border-gray-800">
                <h1 className="text-xl font-bold flex items-center gap-2">
                    <span className="text-blue-500">One</span> Sigma
                </h1>
            </div>

            <nav className="flex-1 p-4 space-y-2">
                <NavLink
                    to="/new"
                    className={({ isActive }) =>
                        `flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${isActive ? 'bg-blue-600 text-white' : 'text-gray-400 hover:bg-gray-800 hover:text-white'}`
                    }
                >
                    <PlusCircle size={20} />
                    <span>New Test</span>
                </NavLink>

                <NavLink
                    to="/run"
                    className={({ isActive }) =>
                        `flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${isActive ? 'bg-blue-600 text-white' : 'text-gray-400 hover:bg-gray-800 hover:text-white'}`
                    }
                >
                    <Play size={20} />
                    <span>Live Run</span>
                </NavLink>

                <NavLink
                    to="/reports"
                    className={({ isActive }) =>
                        `flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${isActive ? 'bg-blue-600 text-white' : 'text-gray-400 hover:bg-gray-800 hover:text-white'}`
                    }
                >
                    <FileText size={20} />
                    <span>Reports</span>
                </NavLink>
            </nav>

            <div className="p-4 border-t border-gray-800">
                <NavLink
                    to="/settings"
                    className={({ isActive }) =>
                        `flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${isActive ? 'bg-blue-600 text-white' : 'text-gray-400 hover:bg-gray-800 hover:text-white'}`
                    }
                >
                    <Settings size={20} />
                    <span>Settings</span>
                </NavLink>
            </div>
        </aside>
    );
};

export default Sidebar;
