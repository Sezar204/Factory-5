import React from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

interface ProtectedRouteProps {
  children: React.ReactNode;
  requiredRoles?: string[];
  factoryId?: string;
}

export function ProtectedRoute({ children, requiredRoles = [], factoryId }: ProtectedRouteProps) {
  const { isAuthenticated, hasRole, hasFactoryAccess } = useAuth();
  const location = useLocation();

  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  if (requiredRoles.length > 0) {
    const hasRequiredRole = requiredRoles.some(role => hasRole(role));
    if (!hasRequiredRole) {
      return (
        <div style={{ padding: '2rem', textAlign: 'center' }}>
          <h2>⛔ Access Denied</h2>
          <p>You don't have the required permissions.</p>
        </div>
      );
    }
  }

  if (factoryId && !hasFactoryAccess(factoryId)) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center' }}>
        <h2>⛔ Access Denied</h2>
        <p>You don't have access to this factory.</p>
      </div>
    );
  }

  return <>{children}</>;
}