import React, { useState, useEffect } from "react";
import { motion } from "framer-motion";
import {
  FaFileAlt,
  FaDownload,
  FaEye,
  FaExclamationTriangle,
  FaCheckCircle,
} from "react-icons/fa";
import axios from "axios";
import { toast } from "react-toastify";
import Navbar from "../components/Navbar";
import "./ReportsPage.css";

function ReportsPage({ user, setUser }) {
  const [scans, setScans] = useState([]);
  const [selectedScan, setSelectedScan] = useState(null);
  const [showDetails, setShowDetails] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchScans();
  }, []);

  const fetchScans = async () => {
    try {
      const response = await axios.get("/api/reports");
      setScans(response.data.reports || []);
      setLoading(false);
    } catch (error) {
      toast.error("Failed to load scan reports");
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

  const handleViewDetails = async (scanId) => {
    try {
      const response = await axios.get(`/api/reports/${scanId}`);
      setSelectedScan(response.data.report);
      setShowDetails(true);
    } catch (error) {
      toast.error("Failed to load scan details");
    }
  };

  const handleDownloadPDF = async (scanId) => {
    try {
      const response = await axios.get(`/api/reports/${scanId}/pdf`, {
        responseType: "blob",
      });

      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", `vuln_scan_report_${scanId}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();

      toast.success("PDF report downloaded!");
    } catch (error) {
      toast.error("Failed to download PDF report");
    }
  };

  const getSeverityColor = (severity) => {
    switch (severity) {
      case "Critical":
        return "#dc2626";
      case "High":
        return "#ea580c";
      case "Medium":
        return "#ca8a04";
      case "Low":
        return "#16a34a";
      default:
        return "#6b7280";
    }
  };

  const getScanStatusIcon = (scan) => {
    if (scan.total_vulnerabilities === 0) {
      return <FaCheckCircle size={40} color="#16a34a" />;
    }
    if (scan.critical_count > 0) {
      return <FaExclamationTriangle size={40} color="#dc2626" />;
    }
    return <FaExclamationTriangle size={40} color="#ea580c" />;
  };

  return (
    <div className="reports-page">
      <Navbar user={user} onLogout={handleLogout} />

      <div className="reports-content">
        <motion.div
          className="reports-header"
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <h1>Scan Reports</h1>
          <p>View and download detailed vulnerability reports</p>
        </motion.div>

        {loading ? (
          <div className="loader-container">
            <div className="loader"></div>
            <p>Loading reports...</p>
          </div>
        ) : scans.length === 0 ? (
          <motion.div
            className="empty-state"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
          >
            <FaFileAlt size={50} color="#9ca3af" />
            <h3>No Scan Reports</h3>
            <p>Start a scan to generate your first security report</p>
          </motion.div>
        ) : (
          <div className="reports-grid">
            {scans.map((scan, index) => (
              <motion.div
                key={scan.id}
                className="report-card"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
              >
                <div className="report-icon-section">
                  {getScanStatusIcon(scan)}
                </div>

                <div className="report-info">
                  <h3>{scan.target_url}</h3>
                  <div className="report-meta">
                    <span className={`badge badge-${scan.status}`}>
                      {scan.status}
                    </span>
                    <span className="report-date">
                      {new Date(scan.started_at).toLocaleDateString()}
                    </span>
                  </div>
                </div>

                <div className="vulnerability-summary">
                  <div className="summary-item">
                    <span className="summary-label">Total</span>
                    <span className="summary-value">
                      {scan.total_vulnerabilities}
                    </span>
                  </div>
                  <div className="summary-item critical">
                    <span className="summary-label">Critical</span>
                    <span className="summary-value">{scan.critical_count}</span>
                  </div>
                  <div className="summary-item high">
                    <span className="summary-label">High</span>
                    <span className="summary-value">{scan.high_count}</span>
                  </div>
                  <div className="summary-item medium">
                    <span className="summary-label">Medium</span>
                    <span className="summary-value">{scan.medium_count}</span>
                  </div>
                  <div className="summary-item low">
                    <span className="summary-label">Low</span>
                    <span className="summary-value">{scan.low_count}</span>
                  </div>
                </div>

                <div className="report-actions">
                  <button
                    className="btn btn-primary btn-sm"
                    onClick={() => handleViewDetails(scan.id)}
                  >
                    <FaEye />
                    View Details
                  </button>
                  <button
                    className="btn btn-secondary btn-sm"
                    onClick={() => handleDownloadPDF(scan.id)}
                  >
                    <FaDownload />
                    Download PDF
                  </button>
                </div>
              </motion.div>
            ))}
          </div>
        )}
      </div>

      {/* Details Modal */}
      {showDetails && selectedScan && (
        <div className="modal" onClick={() => setShowDetails(false)}>
          <motion.div
            className="modal-content modal-xl"
            onClick={(e) => e.stopPropagation()}
            initial={{ scale: 0.9, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
          >
            <div className="modal-header">
              <h2>Scan Details</h2>
              <button
                className="btn-close"
                onClick={() => setShowDetails(false)}
              >
                ×
              </button>
            </div>

            <div className="scan-details-header">
              <div>
                <h3>{selectedScan.target_url}</h3>
                <p>
                  Scan Type: {selectedScan.scan_type} | Started:{" "}
                  {new Date(selectedScan.started_at).toLocaleString()}
                </p>
              </div>
              <button
                className="btn btn-primary"
                onClick={() => handleDownloadPDF(selectedScan.id)}
              >
                <FaDownload />
                Download PDF
              </button>
            </div>

            <div className="vulnerability-stats">
              <div className="stat-box critical">
                <span className="stat-number">
                  {selectedScan.critical_count}
                </span>
                <span className="stat-label">Critical</span>
              </div>
              <div className="stat-box high">
                <span className="stat-number">{selectedScan.high_count}</span>
                <span className="stat-label">High</span>
              </div>
              <div className="stat-box medium">
                <span className="stat-number">{selectedScan.medium_count}</span>
                <span className="stat-label">Medium</span>
              </div>
              <div className="stat-box low">
                <span className="stat-number">{selectedScan.low_count}</span>
                <span className="stat-label">Low</span>
              </div>
            </div>

            <div className="vulnerabilities-details">
              <h3>Detected Vulnerabilities</h3>
              {selectedScan.vulnerabilities.length === 0 ? (
                <div className="no-vulnerabilities">
                  <FaCheckCircle size={30} color="#16a34a" />
                  <p>
                    No vulnerabilities detected. Your application appears
                    secure!
                  </p>
                </div>
              ) : (
                <div className="vulnerabilities-list-details">
                  {selectedScan.vulnerabilities.map((vuln, index) => (
                    <div key={index} className="vulnerability-detail-card">
                      <div className="vuln-detail-header">
                        <h4>{vuln.type}</h4>
                        <span
                          className="severity-badge-large"
                          style={{
                            background: `${getSeverityColor(vuln.severity)}20`,
                            color: getSeverityColor(vuln.severity),
                          }}
                        >
                          {vuln.severity}
                        </span>
                      </div>
                      <p className="vuln-url-detail">{vuln.url}</p>
                      <div className="vuln-detail-section">
                        <h5>Description</h5>
                        <p>{vuln.description}</p>
                      </div>
                      <div className="vuln-detail-section">
                        <h5>Recommendation</h5>
                        <p>{vuln.recommendation}</p>
                      </div>
                      <p className="vuln-detected-time">
                        Detected: {new Date(vuln.detected_at).toLocaleString()}
                      </p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </motion.div>
        </div>
      )}
    </div>
  );
}

export default ReportsPage;
