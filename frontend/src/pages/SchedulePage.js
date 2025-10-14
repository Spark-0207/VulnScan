import React, { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { FaClock, FaPlus, FaTrash, FaEnvelope } from "react-icons/fa";
import axios from "axios";
import { toast } from "react-toastify";
import Navbar from "../components/Navbar";
import "./SchedulePage.css";

function SchedulePage({ user, setUser }) {
  const [schedules, setSchedules] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [formData, setFormData] = useState({
    url: "",
    type: "quick",
    frequency: "daily",
    emailNotifications: true,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchSchedules();
  }, []);

  const fetchSchedules = async () => {
    try {
      const response = await axios.get("/api/scheduled-scans");
      setSchedules(response.data);
      setLoading(false);
    } catch (error) {
      toast.error("Failed to load scheduled scans");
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

  const handleCreateSchedule = async (e) => {
    e.preventDefault();

    if (!formData.url) {
      toast.error("Please enter a URL");
      return;
    }

    try {
      await axios.post("/api/scheduled-scans", formData);
      toast.success("Scan scheduled successfully!");
      setShowModal(false);
      setFormData({
        url: "",
        type: "quick",
        frequency: "daily",
        emailNotifications: true,
      });
      fetchSchedules();
    } catch (error) {
      toast.error(error.response?.data?.error || "Failed to schedule scan");
    }
  };

  const handleDeleteSchedule = async (id) => {
    if (
      !window.confirm("Are you sure you want to delete this scheduled scan?")
    ) {
      return;
    }

    try {
      await axios.delete(`/api/scheduled-scans/${id}`);
      toast.success("Scheduled scan deleted");
      fetchSchedules();
    } catch (error) {
      toast.error("Failed to delete scheduled scan");
    }
  };

  const getFrequencyLabel = (frequency) => {
    const labels = {
      daily: "Every Day",
      weekly: "Every Week",
      monthly: "Every Month",
    };
    return labels[frequency] || frequency;
  };

  return (
    <div className="schedule-page">
      <Navbar user={user} onLogout={handleLogout} />

      <div className="schedule-content">
        <div className="schedule-header">
          <motion.div
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <h1>Scheduled Scans</h1>
            <p>Automate your security scanning with scheduled scans</p>
          </motion.div>
          <button
            className="btn btn-primary"
            onClick={() => setShowModal(true)}
          >
            <FaPlus />
            Schedule New Scan
          </button>
        </div>

        {loading ? (
          <div className="loader-container">
            <div className="loader"></div>
            <p>Loading schedules...</p>
          </div>
        ) : schedules.length === 0 ? (
          <motion.div
            className="empty-state"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
          >
            <FaClock size={50} color="#9ca3af" />
            <h3>No Scheduled Scans</h3>
            <p>Create your first scheduled scan to automate security checks</p>
            <button
              className="btn btn-primary"
              onClick={() => setShowModal(true)}
            >
              <FaPlus />
              Schedule First Scan
            </button>
          </motion.div>
        ) : (
          <div className="schedules-grid">
            {schedules.map((schedule, index) => (
              <motion.div
                key={schedule.id}
                className="schedule-card"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
              >
                <div className="schedule-header-card">
                  <FaClock size={24} color="#2563eb" />
                  <span
                    className={`status-badge ${
                      schedule.enabled ? "active" : "inactive"
                    }`}
                  >
                    {schedule.enabled ? "Active" : "Inactive"}
                  </span>
                </div>

                <div className="schedule-info">
                  <h3>{schedule.target_url}</h3>
                  <div className="schedule-details">
                    <div className="detail-item">
                      <span className="detail-label">Scan Type:</span>
                      <span className="detail-value">{schedule.scan_type}</span>
                    </div>
                    <div className="detail-item">
                      <span className="detail-label">Frequency:</span>
                      <span className="detail-value">
                        {getFrequencyLabel(schedule.frequency)}
                      </span>
                    </div>
                    <div className="detail-item">
                      <span className="detail-label">Next Run:</span>
                      <span className="detail-value">
                        {new Date(schedule.next_run).toLocaleString()}
                      </span>
                    </div>
                    {schedule.email_notifications && (
                      <div className="detail-item">
                        <FaEnvelope color="#16a34a" />
                        <span className="detail-value">
                          Email alerts enabled
                        </span>
                      </div>
                    )}
                  </div>
                </div>

                <button
                  className="btn btn-danger btn-delete"
                  onClick={() => handleDeleteSchedule(schedule.id)}
                >
                  <FaTrash />
                  Delete
                </button>
              </motion.div>
            ))}
          </div>
        )}
      </div>

      {/* Create Schedule Modal */}
      {showModal && (
        <div className="modal" onClick={() => setShowModal(false)}>
          <motion.div
            className="modal-content modal-large"
            onClick={(e) => e.stopPropagation()}
            initial={{ scale: 0.9, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
          >
            <h2>Schedule New Scan</h2>
            <form onSubmit={handleCreateSchedule}>
              <div className="form-group">
                <label>Target URL</label>
                <input
                  type="text"
                  placeholder="https://example.com"
                  value={formData.url}
                  onChange={(e) =>
                    setFormData({ ...formData, url: e.target.value })
                  }
                  required
                />
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label>Scan Type</label>
                  <select
                    value={formData.type}
                    onChange={(e) =>
                      setFormData({ ...formData, type: e.target.value })
                    }
                  >
                    <option value="quick">Quick Scan</option>
                    <option value="comprehensive">Comprehensive Scan</option>
                    <option value="custom">Custom Scan</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>Frequency</label>
                  <select
                    value={formData.frequency}
                    onChange={(e) =>
                      setFormData({ ...formData, frequency: e.target.value })
                    }
                  >
                    <option value="daily">Daily</option>
                    <option value="weekly">Weekly</option>
                    <option value="monthly">Monthly</option>
                  </select>
                </div>
              </div>

              <div className="form-group">
                <label className="checkbox-label">
                  <input
                    type="checkbox"
                    checked={formData.emailNotifications}
                    onChange={(e) =>
                      setFormData({
                        ...formData,
                        emailNotifications: e.target.checked,
                      })
                    }
                  />
                  <span>
                    Send email notifications when vulnerabilities are found
                  </span>
                </label>
              </div>

              <div className="modal-actions">
                <button type="submit" className="btn btn-primary">
                  <FaClock />
                  Schedule Scan
                </button>
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => setShowModal(false)}
                >
                  Cancel
                </button>
              </div>
            </form>
          </motion.div>
        </div>
      )}
    </div>
  );
}

export default SchedulePage;
