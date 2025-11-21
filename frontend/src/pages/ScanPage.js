import React, { useState, useEffect } from "react";
import { motion } from "framer-motion";
import {
  FaShieldAlt,
  FaSpinner,
  FaCheckCircle,
  FaExclamationTriangle,
} from "react-icons/fa";
import axios from "axios";
import { toast } from "react-toastify";
import io from "socket.io-client";
import Navbar from "../components/Navbar";
import "./ScanPage.css";

function ScanPage({ user, setUser }) {
  const [scanData, setScanData] = useState({
    url: "",
    type: "quick",
  });
  const [scanning, setScanning] = useState(false);
  const [scanProgress, setScanProgress] = useState(0);
  const [scanMessage, setScanMessage] = useState("");
  const [vulnerabilities, setVulnerabilities] = useState([]);
  const [currentScanId, setCurrentScanId] = useState(null);
  const [socket, setSocket] = useState(null);

  useEffect(() => {
    // Connect to Socket.IO
    const newSocket = io("http://localhost:5000");
    setSocket(newSocket);

    newSocket.on("scan_update", (data) => {
      if (data.scan_id === currentScanId) {
        setScanProgress(data.progress || 0);
        setScanMessage(data.message || "");

        if (data.status === "completed") {
          setScanning(false);
          toast.success(
            `Scan completed! Found ${data.vulnerabilities} vulnerabilities`
          );
        }
      }
    });

    newSocket.on("vulnerability_found", (data) => {
      if (data.scan_id === currentScanId) {
        setVulnerabilities((prev) => [...prev, data.vulnerability]);
        toast.warning(`Vulnerability found: ${data.vulnerability.type}`);
      }
    });

    return () => {
      newSocket.close();
    };
  }, [currentScanId]);

  const handleLogout = async () => {
    try {
      await axios.post("/api/auth/logout");
      setUser(null);
      toast.success("Logged out successfully");
    } catch (error) {
      toast.error("Logout failed");
    }
  };

  const handleStartScan = async (e) => {
    e.preventDefault();

    if (!scanData.url) {
      toast.error("Please enter a URL");
      return;
    }

    // Validate URL format (localhost/127.0.0.1 only for security)
    const localhostPattern = /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?(\/.*)?$/;
    if (!localhostPattern.test(scanData.url)) {
      toast.error("Only localhost and 127.0.0.1 URLs are allowed for security scanning");
      return;
    }

    try {
      setScanning(true);
      setScanProgress(0);
      setScanMessage("Initializing vulnerability scan...");
      setVulnerabilities([]);

      // Start vulnerability scan
      const response = await axios.post("/scan", { url: scanData.url });
      const jobId = response.data.job_id;
      setCurrentScanId(jobId);
      toast.success("Vulnerability scan started successfully!");

      // Start polling for status
      startStatusPolling(jobId);
    } catch (error) {
      toast.error(error.response?.data?.error || "Failed to start ZAP scan");
      setScanning(false);
    }
  };

  const startStatusPolling = (jobId) => {
    const pollInterval = setInterval(async () => {
      try {
        const response = await axios.get(`/scan/${jobId}`);
        const status = response.data;

        setScanProgress(status.progress || 0);
        setScanMessage(`Status: ${status.status} - Progress: ${status.progress}%`);

        if (status.status === 'finished') {
          clearInterval(pollInterval);
          setScanning(false);
          toast.success("Scan completed!");
          
          // Load alerts
          const alertsResponse = await axios.get(`/scan/${jobId}/alerts`);
          const alerts = alertsResponse.data.alerts || [];
          
          // Convert alerts to vulnerability format
          const vulns = alerts.map(alert => ({
            type: alert.name || alert.alert,
            severity: alert.risk || 'Low',
            url: alert.url,
            description: alert.description,
            solution: alert.solution,
            parameter: alert.param || alert.parameter
          }));
          
          setVulnerabilities(vulns);
          
        } else if (status.status === 'error') {
          clearInterval(pollInterval);
          setScanning(false);
          toast.error(status.error || "Scan failed");
        }
      } catch (error) {
        console.error("Polling error:", error);
      }
    }, 3000); // Poll every 3 seconds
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

  return (
    <div className="scan-page">
      <Navbar user={user} onLogout={handleLogout} />

      <div className="scan-content">
        <motion.div
          className="scan-header"
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <h1>Start New Vulnerability Scan</h1>
          <p>Enter your website URL and select scan type</p>
        </motion.div>

        <motion.div
          className="scan-form-container"
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.2 }}
        >
          <form onSubmit={handleStartScan} className="scan-form">
            <div className="form-group">
              <label>Target URL</label>
              <input
                type="text"
                placeholder="https://example.com"
                value={scanData.url}
                onChange={(e) =>
                  setScanData({ ...scanData, url: e.target.value })
                }
                disabled={scanning}
              />
            </div>

            <div className="form-group">
              <label>Scan Type</label>
              <select
                value={scanData.type}
                onChange={(e) =>
                  setScanData({ ...scanData, type: e.target.value })
                }
                disabled={scanning}
              >
                <option value="quick">Quick Scan (5-10 minutes)</option>
                <option value="comprehensive">
                  Comprehensive Scan (15-30 minutes)
                </option>
                <option value="custom">Custom Scan (10-20 minutes)</option>
              </select>
            </div>

            <button
              type="submit"
              className="btn btn-primary btn-large"
              disabled={scanning}
            >
              {scanning ? (
                <>
                  <FaSpinner className="spin-icon" />
                  Scanning...
                </>
              ) : (
                <>
                  <FaShieldAlt />
                  Start Scan
                </>
              )}
            </button>
          </form>
        </motion.div>

        {scanning && (
          <motion.div
            className="scan-progress-container"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <div className="progress-header">
              <h3>Scan in Progress</h3>
              <span className="progress-percentage">{scanProgress}%</span>
            </div>
            <div className="progress-bar">
              <div
                className="progress-fill"
                style={{ width: `${scanProgress}%` }}
              ></div>
            </div>
            <p className="progress-message">
              <FaSpinner className="spin-icon" />
              {scanMessage}
            </p>
          </motion.div>
        )}

        {vulnerabilities.length > 0 && (
          <motion.div
            className="vulnerabilities-container"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <h3>Detected Vulnerabilities ({vulnerabilities.length})</h3>
            <div className="vulnerabilities-list">
              {vulnerabilities.map((vuln, index) => (
                <motion.div
                  key={index}
                  className="vulnerability-card"
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.1 }}
                >
                  <div className="vuln-header">
                    <div
                      className="vuln-icon"
                      style={{ color: getSeverityColor(vuln.severity) }}
                    >
                      <FaExclamationTriangle />
                    </div>
                    <div className="vuln-info">
                      <h4>{vuln.type}</h4>
                      <span
                        className="severity-badge"
                        style={{
                          background: `${getSeverityColor(vuln.severity)}20`,
                          color: getSeverityColor(vuln.severity),
                        }}
                      >
                        {vuln.severity}
                      </span>
                    </div>
                  </div>
                  <p className="vuln-url">{vuln.url}</p>
                  <p className="vuln-description">{vuln.description}</p>
                </motion.div>
              ))}
            </div>
          </motion.div>
        )}

        {!scanning && vulnerabilities.length === 0 && currentScanId && (
          <motion.div
            className="scan-complete"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
          >
            <FaCheckCircle size={50} color="#16a34a" />
            <h3>No Vulnerabilities Found!</h3>
            <p>Your website appears to be secure</p>
          </motion.div>
        )}
      </div>
    </div>
  );
}

export default ScanPage;
