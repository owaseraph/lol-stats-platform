import { Outlet, NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function AppLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate('/login');
  }

  function navClass({ isActive }) {
    return isActive ? 'active' : undefined;
  }

  return (
    <div>
      <header className="app-header">
        <nav className="app-nav">
          <NavLink to="/" end className={navClass}>Dashboard</NavLink>
          <NavLink to="/search" className={navClass}>Search</NavLink>
          <NavLink to="/friends" className={navClass}>Friends</NavLink>
          <NavLink to="/compare" className={navClass}>Compare</NavLink>
          <NavLink to="/profile" className={navClass}>Profile</NavLink>
        </nav>

        <div className="app-header-user">
          <span>{user?.display_name || user?.username}</span>
          <button className="btn btn-sm" onClick={handleLogout}>Log out</button>
        </div>
      </header>

      <main className="app-main">
        <Outlet />
      </main>
    </div>
  );
}