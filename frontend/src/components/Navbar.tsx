import { NavLink } from 'react-router-dom';

const Navbar = () => {
    return (
        <nav className="text-white border-b-2 border-gray-600 px-8 py-4" style={{ backgroundColor: '#5f5f5fff', display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingLeft: '1rem', paddingRight: '1rem' }}>
            {/* Title on the left */}
            <h1 className="text-2xl font-bold" style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <span style={{ color: '#3b82f6' }}>One Sigma </span>
            </h1>

            {/* Navigation buttons on the right */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
                <NavLink
                    to="/new"
                    className={({ isActive }) =>
                        `px-4 py-2 rounded-lg transition-colors ${isActive ? 'bg-blue-600 text-white' : 'text-gray-200 hover:bg-gray-600 hover:text-white'}`
                    }
                    style={{ textDecoration: 'none' }}
                >
                    New Test
                </NavLink>

                <NavLink
                    to="/run"
                    className={({ isActive }) =>
                        `px-4 py-2 rounded-lg transition-colors ${isActive ? 'bg-blue-600 text-white' : 'text-gray-200 hover:bg-gray-600 hover:text-white'}`
                    }
                    style={{ textDecoration: 'none' }}
                >
                    Live Run
                </NavLink>

                <NavLink
                    to="/reports"
                    className={({ isActive }) =>
                        `px-4 py-2 rounded-lg transition-colors ${isActive ? 'bg-blue-600 text-white' : 'text-gray-200 hover:bg-gray-600 hover:text-white'}`
                    }
                    style={{ textDecoration: 'none' }}
                >
                    Reports
                </NavLink>

                <NavLink
                    to="/settings"
                    className={({ isActive }) =>
                        `px-4 py-2 rounded-lg transition-colors ${isActive ? 'bg-blue-600 text-white' : 'text-gray-200 hover:bg-gray-600 hover:text-white'}`
                    }
                    style={{ textDecoration: 'none' }}
                >
                    Settings
                </NavLink>
            </div>
        </nav>
    );
};

export default Navbar;
