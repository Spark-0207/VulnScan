import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import {
  FaShieldAlt,
  FaBug,
  FaExclamationTriangle,
  FaClock,
  FaSignOutAlt,
} from "react-icons/fa";
import axios from "axios";
import { toast } from "react-toastify";
import Navbar from "../components/Navbar";
import "./Dashboard.css";

function Dashboard({ user, setUser }) {
  const navigate = useNavigate();
  const [stats, setStats] = useState({
    total_scans: 0,
    total_vulnerabilities: 0,
    critical_vulnerabilities: 0,
    recent_scans: [],
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardStats();
  }, []);

  const fetchDashboardStats = async () => {
    try {
      const response = await axios.get("/api/dashboard/stats");
      setStats(response.data);
      setLoading(false);
    } catch (error) {
      toast.error("Failed to load dashboard stats");
      setLoading(false);
    }
  };

  const handleLogout = async () => {
    try {
      await axios.post("/api/auth/logout");
      setUser(null);
      toast.success("Logged out successfully");
    } catch (error) {
      toast.error("Logout failed");
    }
  };

  if (loading) {
    return (
      <div className="dashboard">
        <Navbar user={user} onLogout={handleLogout} />
        <div className="dashboard-content">
          <div className="loader-container">
            <div className="loader"></div>
            <p>Loading dashboard...</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="dashboard">
      <Navbar user={user} onLogout={handleLogout} />

      <div className="dashboard-content">
        <div className="dashboard-header">
          <motion.div
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <h1>Welcome back, {user.name}!</h1>
            <p>Here's an overview of your security scans</p>
          </motion.div>
        </div>

        {/* Stats Grid */}
        <div className="stats-grid">
          <motion.div
            className="stat-card"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.1 }}
          >
            <div
              className="stat-icon"
              style={{ background: "#dbeafe", color: "#2563eb" }}
            >
              <FaShieldAlt />
            </div>
            <div className="stat-info">
              <h3>{stats.total_scans}</h3>
              <p>Total Scans</p>
            </div>
          </motion.div>

          <motion.div
            className="stat-card"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.2 }}
          >
            <div
              className="stat-icon"
              style={{ background: "#fef3c7", color: "#d97706" }}
            >
              <FaBug />
            </div>
            <div className="stat-info">
              <h3>{stats.total_vulnerabilities}</h3>
              <p>Vulnerabilities Found</p>
            </div>
          </motion.div>

          <motion.div
            className="stat-card"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.3 }}
          >
            <div
              className="stat-icon"
              style={{ background: "#fee2e2", color: "#dc2626" }}
            >
              <FaExclamationTriangle />
            </div>
            <div className="stat-info">
              <h3>{stats.critical_vulnerabilities}</h3>
              <p>Critical Issues</p>
            </div>
          </motion.div>
        </div>

        {/* Quick Actions */}
        <motion.div
          className="quick-actions"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
        >
          <h2>Quick Actions</h2>
          <div className="actions-grid">
            <button className="action-card" onClick={() => navigate("/scan")}>
              <FaShieldAlt size={30} />
              <h3>New Scan</h3>
              <p>Start a new vulnerability scan</p>
            </button>
            <button
              className="action-card"
              onClick={() => navigate("/schedule")}
            >
              <FaClock size={30} />
              <h3>Schedule Scan</h3>
              <p>Schedule automated scans</p>
            </button>
            <button
              className="action-card"
              onClick={() => navigate("/reports")}
            >
              <FaBug size={30} />
              <h3>View Reports</h3>
              <p>See all scan reports</p>
            </button>
          </div>
        </motion.div>

        {/* Recent Scans */}
        <motion.div
          className="recent-scans"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
        >
          <h2>Recent Scans</h2>
          {stats.recent_scans.length === 0 ? (
            <div className="empty-state">
              <FaShieldAlt size={50} color="#9ca3af" />
              <p>No scans yet. Start your first scan!</p>
              <button
                className="btn btn-primary"
                onClick={() => navigate("/scan")}
              >
                Start Scanning
              </button>
            </div>
          ) : (
            <div className="scans-table">
              <table>
                <thead>
                  <tr>
                    <th>Target URL</th>
                    <th>Status</th>
                    <th>Started</th>
                    <th>Vulnerabilities</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {stats.recent_scans.map((scan) => (
                    <tr key={scan.id}>
                      <td>{scan.target_url}</td>
                      <td>
                        <span className={`badge badge-${scan.status}`}>
                          {scan.status}
                        </span>
                      </td>
                      <td>{new Date(scan.started_at).toLocaleDateString()}</td>
                      <td>
                        <span className="vulnerability-count">
                          {scan.total_vulnerabilities || 0}
                        </span>
                      </td>
                      <td>
                        <button
                          className="btn btn-secondary btn-sm"
                          onClick={() => navigate("/reports")}
                        >
                          View Details
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </motion.div>
      </div>
    </div>
  );
}

export default Dashboard;
