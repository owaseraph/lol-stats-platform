import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

/**
 * Wraps a page that requires login. Redirects to /login if there's no
 * authenticated user. Shows nothing (or a loading state) while the
 * initial session-restore check from AuthContext is still running -
 * without this, a logged-in user would flash-redirect to /login on
 * every page refresh before their session finishes restoring.
 */
export default function ProtectedRoute({ children }) {
  const { isAuthenticated, isLoading } = useAuth();

  if (isLoading) {
    return <h1>Loading...</h1>;
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return children;
}