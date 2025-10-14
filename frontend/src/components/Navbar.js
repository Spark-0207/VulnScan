import React from "react";
import { useNavigate, useLocation } from "react-router-dom";
import {
  FaShieldAlt,
  FaHome,
  FaSearch,
  FaClock,
  FaFileAlt,
  FaSignOutAlt,
} from "react-icons/fa";
import "./Navbar.css";

function Navbar({ user, onLogout }) {
  const navigate = useNavigate();
  const location = useLocation();

  const menuItems = [
    { path: "/dashboard", label: "Dashboard", icon: <FaHome /> },
    { path: "/scan", label: "New Scan", icon: <FaSearch /> },
    { path: "/schedule", label: "Schedule", icon: <FaClock /> },
    { path: "/reports", label: "Reports", icon: <FaFileAlt /> },
  ];

  return (
    <nav className="app-navbar">
      <div className="navbar-container">
        <div className="navbar-logo" onClick={() => navigate("/dashboard")}>
          <FaShieldAlt />
          <span>VulnScan</span>
        </div>

        <div className="navbar-menu">
          {menuItems.map((item) => (
            <button
              key={item.path}
              className={`navbar-item ${
                location.pathname === item.path ? "active" : ""
              }`}
              onClick={() => navigate(item.path)}
            >
              {item.icon}
              <span>{item.label}</span>
            </button>
          ))}
        </div>

        <div className="navbar-user">
          <div className="user-info">
            <div className="user-avatar">
              {user.name.charAt(0).toUpperCase()}
            </div>
            <span>{user.name}</span>
          </div>
          <button className="btn-logout" onClick={onLogout}>
            <FaSignOutAlt />
            <span>Logout</span>
          </button>
        </div>
      </div>
    </nav>
  );
}

export default Navbar;
