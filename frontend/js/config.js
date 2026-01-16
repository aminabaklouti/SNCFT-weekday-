// config.js - Configuration file

// Determine API URL based on environment
const API_URL = window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1"
  ? "http://127.0.0.1:5000/api"
  : "http://backend:5000/api";

console.log("API URL configured:", API_URL);
