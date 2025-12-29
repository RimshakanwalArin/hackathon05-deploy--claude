// [T027] Header Component
// Main application header with navigation and user menu

import React from 'react';
import Link from 'next/link';
import { useAuth } from '@/context';

export interface HeaderProps {
  title?: string;
  onMenuClick?: () => void;
}

export function Header({ title = 'Task Management', onMenuClick }: HeaderProps) {
  const { user, isAuthenticated, logout } = useAuth();

  const handleLogout = async () => {
    if (confirm('Are you sure you want to logout?')) {
      await logout();
    }
  };

  return (
    <header className="header">
      <div className="header-container">
        <div className="header-left">
          <button
            className="header-menu-btn"
            onClick={onMenuClick}
            aria-label="Toggle menu"
          >
            ☰
          </button>
          <Link href="/" className="header-logo">
            <span className="logo-text">{title}</span>
          </Link>
        </div>

        <div className="header-right">
          {isAuthenticated && user ? (
            <div className="user-menu">
              <span className="user-name">{user.name}</span>
              <button
                className="header-btn header-btn-logout"
                onClick={handleLogout}
              >
                Logout
              </button>
            </div>
          ) : (
            <button className="header-btn header-btn-primary">
              Login
            </button>
          )}
        </div>
      </div>

      <style jsx>{`
        .header {
          background-color: #fff;
          border-bottom: 1px solid #e0e0e0;
          box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
          position: sticky;
          top: 0;
          z-index: 100;
        }

        .header-container {
          max-width: 1400px;
          margin: 0 auto;
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 0 1rem;
          height: 60px;
        }

        .header-left {
          display: flex;
          align-items: center;
          gap: 1rem;
        }

        .header-menu-btn {
          background: none;
          border: none;
          font-size: 1.5rem;
          cursor: pointer;
          color: #333;
          padding: 0.5rem;
          display: none;
          @media (max-width: 768px) {
            display: block;
          }
        }

        .header-logo {
          display: flex;
          align-items: center;
          text-decoration: none;
          color: #1976d2;
          font-size: 1.25rem;
          font-weight: 600;
          transition: color 0.2s ease;
        }

        .header-logo:hover {
          color: #1565c0;
        }

        .logo-text {
          white-space: nowrap;
        }

        .header-right {
          display: flex;
          align-items: center;
          gap: 1rem;
        }

        .user-menu {
          display: flex;
          align-items: center;
          gap: 1rem;
        }

        .user-name {
          color: #666;
          font-size: 0.95rem;
          white-space: nowrap;
        }

        .header-btn {
          padding: 0.5rem 1rem;
          border: 1px solid #ddd;
          border-radius: 4px;
          background-color: #fff;
          color: #333;
          cursor: pointer;
          font-size: 0.95rem;
          transition: all 0.2s ease;
          white-space: nowrap;
        }

        .header-btn:hover {
          background-color: #f5f5f5;
          border-color: #999;
        }

        .header-btn-primary {
          background-color: #1976d2;
          color: #fff;
          border-color: #1976d2;
        }

        .header-btn-primary:hover {
          background-color: #1565c0;
          border-color: #1565c0;
        }

        .header-btn-logout {
          background-color: #fff;
          color: #d32f2f;
          border-color: #d32f2f;
        }

        .header-btn-logout:hover {
          background-color: #ffebee;
        }

        @media (max-width: 768px) {
          .header-container {
            height: 56px;
          }

          .user-name {
            display: none;
          }
        }
      `}</style>
    </header>
  );
}

export default Header;
