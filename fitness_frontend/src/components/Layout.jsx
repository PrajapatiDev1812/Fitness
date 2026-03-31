import { Link, useNavigate, useLocation } from 'react-router-dom';
import './Layout.css';

function Layout({ children }) {
    const navigate = useNavigate();
    const location = useLocation();

    const handleLogout = () => {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        navigate('/login');
    };

    return (
        <div className="layout-container">
            <nav className="top-navbar">
                <Link to="/dashboard" className="navbar-brand">🏋️ FitAI</Link>
                <div className="navbar-links">
                    <Link to="/dashboard" className={`nav-link ${location.pathname === '/dashboard' ? 'active' : ''}`}>Dashboard</Link>
                    <Link to="/nutrition" className={`nav-link ${location.pathname === '/nutrition' ? 'active' : ''}`}>Nutrition</Link>
                    <Link to="/workouts" className={`nav-link ${location.pathname === '/workouts' ? 'active' : ''}`}>Workouts</Link>
                    <Link to="/assistant" className={`nav-link ${location.pathname === '/assistant' ? 'active' : ''}`}>🤖 AI Coach</Link>
                    <Link to="/planner" className={`nav-link ${location.pathname === '/planner' ? 'active' : ''}`}>Planner</Link>
                    <Link to="/profile" className={`nav-link ${location.pathname === '/profile' ? 'active' : ''}`}>Profile</Link>
                </div>
                <button className="btn-logout" onClick={handleLogout}>Logout</button>
            </nav>
            <main className="main-content">
                {children}
            </main>
        </div>
    );
}

export default Layout;
