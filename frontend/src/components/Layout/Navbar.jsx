import React from 'react';
import { NavLink } from 'react-router-dom';
import './Navbar.css';

const Navbar = () => {
    return (
        <nav className="navbar">
            <div className="navbar-brand">
                <h1>One Sigma</h1>
            </div>
            <div className="navbar-links">
                <NavLink to="/" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
                    New Test
                </NavLink>
                <NavLink to="/live-test" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
                    Live Test
                </NavLink>
                <NavLink to="/reports" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
                    Reports
                </NavLink>
                <NavLink to="/settings" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
                    Settings
                </NavLink>
            </div>
        </nav>
    );
};

export default Navbar;
