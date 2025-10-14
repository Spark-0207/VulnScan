# VulnScan Frontend

React frontend for VulnScan vulnerability scanner.

## Setup

```bash
npm install
```

## Development

```bash
npm start
```

Runs on http://localhost:3000

## Build for Production

```bash
npm run build
```

Creates optimized production build in `build/` directory.

## Configuration

Backend API URL is set in `src/App.js`:

```javascript
axios.defaults.baseURL = "http://localhost:5000";
```

Change this for production deployment.
