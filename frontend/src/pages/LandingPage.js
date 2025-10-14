import React, { useState } from "react";
import { motion } from "framer-motion";
import {
  FaShieldAlt,
  FaBolt,
  FaChartLine,
  FaClock,
  FaEnvelope,
  FaRobot,
} from "react-icons/fa";
import axios from "axios";
import { toast } from "react-toastify";
import "./LandingPage.css";

function LandingPage({ setUser }) {
  const [showLoginModal, setShowLoginModal] = useState(false);
  const [showRegisterModal, setShowRegisterModal] = useState(false);
  const [loginData, setLoginData] = useState({ email: "", password: "" });
  const [registerData, setRegisterData] = useState({
    name: "",
    email: "",
    password: "",
  });

  const handleLogin = async (e) => {
    e.preventDefault();
    try {
      const response = await axios.post("/api/auth/login", loginData);
      setUser(response.data.user);
      toast.success("Login successful!");
      setShowLoginModal(false);
    } catch (error) {
      toast.error(error.response?.data?.error || "Login failed");
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    try {
      const response = await axios.post("/api/auth/register", registerData);
      setUser(response.data.user);
      toast.success("Registration successful!");
      setShowRegisterModal(false);
    } catch (error) {
      toast.error(error.response?.data?.error || "Registration failed");
    }
  };

  return (
    <div className="landing-page">
      {/* Navigation */}
      <nav className="navbar">
        <div className="nav-container">
          <div className="logo">
            <FaShieldAlt className="logo-icon" />
            <span>VulnScan</span>
          </div>
          <div className="nav-links">
            <a href="#features">Features</a>
            <a href="#how-it-works">How It Works</a>
            <a href="#testimonials">Testimonials</a>
          </div>
          <div className="auth-buttons">
            <button
              className="btn btn-secondary"
              onClick={() => setShowLoginModal(true)}
            >
              Login
            </button>
            <button
              className="btn btn-primary"
              onClick={() => setShowRegisterModal(true)}
            >
              Sign Up
            </button>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="hero">
        <div className="hero-container">
          <motion.div
            className="hero-content"
            initial={{ opacity: 0, x: -50 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.8 }}
          >
            <h1>Find Vulnerabilities Before They Find You</h1>
            <p>
              VulnScan provides advanced vulnerability scanning that identifies
              security weaknesses across your entire web infrastructure in
              real-time.
            </p>
            <div className="hero-buttons">
              <button
                className="btn btn-primary"
                onClick={() => setShowRegisterModal(true)}
              >
                Start Free Scan
              </button>
              <button
                className="btn btn-outline-white"
                onClick={() => setShowLoginModal(true)}
              >
                Get Started
              </button>
            </div>
          </motion.div>
          <motion.div
            className="hero-image"
            initial={{ opacity: 0, x: 50 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.8 }}
          >
            <div className="scan-animation-box">
              <div className="scan-line"></div>
              <div className="scan-content">
                <FaShieldAlt size={80} color="#2563eb" />
                <p>Real-Time Scanning</p>
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="features">
        <div className="section-container">
          <div className="section-header">
            <h2>Powerful Security Features</h2>
            <p>
              Comprehensive vulnerability detection designed for modern web
              applications
            </p>
          </div>
          <div className="features-grid">
            {[
              {
                icon: <FaBolt />,
                title: "Real-Time Scanning",
                description:
                  "Continuous monitoring with immediate detection of vulnerabilities as they emerge.",
                color: "#2563eb",
              },
              {
                icon: <FaClock />,
                title: "Scan Scheduling",
                description:
                  "Schedule one-time or recurring scans to ensure continuous protection.",
                color: "#16a34a",
              },
              {
                icon: <FaRobot />,
                title: "Smart Attack Simulation",
                description:
                  "Advanced retry system performs deep attacks to uncover hidden vulnerabilities.",
                color: "#9333ea",
              },
              {
                icon: <FaEnvelope />,
                title: "Email Alerts",
                description:
                  "Instant notifications when critical vulnerabilities are discovered.",
                color: "#dc2626",
              },
              {
                icon: <FaChartLine />,
                title: "Detailed Reports",
                description:
                  "Generate comprehensive PDF reports with severity analysis and fixes.",
                color: "#d97706",
              },
              {
                icon: <FaShieldAlt />,
                title: "Multi-Attack Testing",
                description:
                  "Tests for SQL Injection, XSS, CSRF, Command Injection, and more.",
                color: "#4f46e5",
              },
            ].map((feature, index) => (
              <motion.div
                key={index}
                className="feature-card"
                initial={{ opacity: 0, y: 50 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: index * 0.1 }}
                viewport={{ once: true }}
              >
                <div className="feature-icon" style={{ color: feature.color }}>
                  {feature.icon}
                </div>
                <h3>{feature.title}</h3>
                <p>{feature.description}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="how-it-works">
        <div className="section-container">
          <div className="section-header">
            <h2>How VulnScan Works</h2>
            <p>Simple three-step process to secure your web applications</p>
          </div>
          <div className="steps-grid">
            {[
              {
                number: "1",
                title: "Enter URL",
                description: "Simply paste your website URL to begin scanning",
              },
              {
                number: "2",
                title: "Select Scan Type",
                description: "Choose comprehensive, quick, or custom scanning",
              },
              {
                number: "3",
                title: "Get Results",
                description:
                  "Receive detailed reports with actionable recommendations",
              },
            ].map((step, index) => (
              <motion.div
                key={index}
                className="step-card"
                initial={{ opacity: 0, scale: 0.8 }}
                whileInView={{ opacity: 1, scale: 1 }}
                transition={{ duration: 0.5, delay: index * 0.2 }}
                viewport={{ once: true }}
              >
                <div className="step-number">{step.number}</div>
                <h3>{step.title}</h3>
                <p>{step.description}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Testimonials */}
      <section id="testimonials" className="testimonials">
        <div className="section-container">
          <div className="section-header">
            <h2>Trusted by Security Teams</h2>
            <p>See what our customers say about VulnScan</p>
          </div>
          <div className="testimonials-grid">
            {[
              {
                name: "Karan Bhatt",
                role: "Security Engineer, TechCorp Inc.",
                text: "VulnScan has reduced our vulnerability detection time by 85%. The automated features are game-changing.",
                avatar: "KB",
              },
              {
                name: "Aaditi Patel",
                role: "Security Analyst, FinanceBank",
                text: "The scheduled scanning and email alerts keep our team informed 24/7. Best security tool we use.",
                avatar: "AP",
              },
            ].map((testimonial, index) => (
              <motion.div
                key={index}
                className="testimonial-card"
                initial={{ opacity: 0, y: 30 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: index * 0.2 }}
                viewport={{ once: true }}
              >
                <div className="testimonial-header">
                  <div className="testimonial-avatar">{testimonial.avatar}</div>
                  <div>
                    <h4>{testimonial.name}</h4>
                    <p>{testimonial.role}</p>
                  </div>
                </div>
                <p className="testimonial-text">"{testimonial.text}"</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="cta">
        <div className="section-container">
          <h2>Ready to Secure Your Applications?</h2>
          <p>
            Start scanning in minutes with our powerful vulnerability detection
            platform.
          </p>
          <button
            className="btn btn-primary"
            onClick={() => setShowRegisterModal(true)}
          >
            Start Free Trial
          </button>
        </div>
      </section>

      {/* Footer */}
      <footer className="footer">
        <div className="footer-content">
          <div className="footer-col">
            <h3>VulnScan</h3>
            <p>Advanced web vulnerability scanner for modern security teams.</p>
          </div>
          <div className="footer-col">
            <h3>Product</h3>
            <ul>
              <li>
                <a href="#features">Features</a>
              </li>
              <li>
                <a href="#how-it-works">How It Works</a>
              </li>
              <li>
                <a href="#pricing">Pricing</a>
              </li>
            </ul>
          </div>
          <div className="footer-col">
            <h3>Company</h3>
            <ul>
              <li>
                <a href="#about">About</a>
              </li>
              <li>
                <a href="#contact">Contact</a>
              </li>
              <li>
                <a href="#careers">Careers</a>
              </li>
            </ul>
          </div>
        </div>
        <div className="footer-bottom">
          <p>&copy; 2024 VulnScan. All rights reserved.</p>
        </div>
      </footer>

      {/* Login Modal */}
      {showLoginModal && (
        <div className="modal" onClick={() => setShowLoginModal(false)}>
          <motion.div
            className="modal-content"
            onClick={(e) => e.stopPropagation()}
            initial={{ scale: 0.9, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
          >
            <h2>Login to VulnScan</h2>
            <form onSubmit={handleLogin}>
              <div className="form-group">
                <label>Email</label>
                <input
                  type="email"
                  required
                  value={loginData.email}
                  onChange={(e) =>
                    setLoginData({ ...loginData, email: e.target.value })
                  }
                />
              </div>
              <div className="form-group">
                <label>Password</label>
                <input
                  type="password"
                  required
                  value={loginData.password}
                  onChange={(e) =>
                    setLoginData({ ...loginData, password: e.target.value })
                  }
                />
              </div>
              <button
                type="submit"
                className="btn btn-primary"
                style={{ width: "100%" }}
              >
                Login
              </button>
            </form>
            <button
              className="btn btn-secondary"
              style={{ width: "100%", marginTop: "1rem" }}
              onClick={() => setShowLoginModal(false)}
            >
              Cancel
            </button>
          </motion.div>
        </div>
      )}

      {/* Register Modal */}
      {showRegisterModal && (
        <div className="modal" onClick={() => setShowRegisterModal(false)}>
          <motion.div
            className="modal-content"
            onClick={(e) => e.stopPropagation()}
            initial={{ scale: 0.9, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
          >
            <h2>Create Account</h2>
            <form onSubmit={handleRegister}>
              <div className="form-group">
                <label>Full Name</label>
                <input
                  type="text"
                  required
                  value={registerData.name}
                  onChange={(e) =>
                    setRegisterData({ ...registerData, name: e.target.value })
                  }
                />
              </div>
              <div className="form-group">
                <label>Email</label>
                <input
                  type="email"
                  required
                  value={registerData.email}
                  onChange={(e) =>
                    setRegisterData({ ...registerData, email: e.target.value })
                  }
                />
              </div>
              <div className="form-group">
                <label>Password</label>
                <input
                  type="password"
                  required
                  value={registerData.password}
                  onChange={(e) =>
                    setRegisterData({
                      ...registerData,
                      password: e.target.value,
                    })
                  }
                />
              </div>
              <button
                type="submit"
                className="btn btn-primary"
                style={{ width: "100%" }}
              >
                Create Account
              </button>
            </form>
            <button
              className="btn btn-secondary"
              style={{ width: "100%", marginTop: "1rem" }}
              onClick={() => setShowRegisterModal(false)}
            >
              Cancel
            </button>
          </motion.div>
        </div>
      )}
    </div>
  );
}

export default LandingPage;
