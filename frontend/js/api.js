// api.js - API utilities and helpers

// Get authorization headers with token
function authHeaders() {
  const token = localStorage.getItem("access_token");
  return {
    "Content-Type": "application/json",
    "Authorization": `Bearer ${token}`
  };
}

// Generic API call function with error handling
async function apiCall(endpoint, options = {}) {
  const url = `${API_URL}${endpoint}`;
  
  const config = {
    ...options,
    headers: {
      ...authHeaders(),
      ...options.headers
    }
  };

  try {
    const response = await fetch(url, config);
    
    // Handle 401 - Token expired or invalid
    if (response.status === 401) {
      console.warn("Token expired or invalid, redirecting to login...");
      localStorage.clear();
      window.location.href = "index.html";
      return null;
    }

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.message || data.msg || `HTTP error ${response.status}`);
    }

    return data;
  } catch (error) {
    console.error(`API call error for ${endpoint}:`, error);
    throw error;
  }
}

// Dashboard API
async function getDashboardData() {
  return apiCall("/dashboard/me");
}

// Train trips API
async function getAllTrainTrips() {
  return apiCall("/train-trips");
}

async function createTrainTrip(tripData) {
  return apiCall("/train-trips", {
    method: "POST",
    body: JSON.stringify(tripData)
  });
}

// User trips API
async function declareUserTrip(trainTripId) {
  return apiCall("/user-trips", {
    method: "POST",
    body: JSON.stringify({ train_trip_id: trainTripId })
  });
}

async function getUserTripWeekdayStatus(userTripId) {
  return apiCall(`/user-trips/${userTripId}/weekday-status`);
}

async function applyRewardToTrip(userTripId) {
  return apiCall(`/user-trips/${userTripId}/apply-reward`, {
    method: "POST"
  });
}

// Rewards API
async function getRewardEvents() {
  return apiCall("/reward-events");
}

// Offers API
async function getActiveOffers() {
  return apiCall("/weekday-offers");
}

async function createWeekdayOffer(offerData) {
  return apiCall("/weekday-offers", {
    method: "POST",
    body: JSON.stringify(offerData)
  });
}

// Incentives API
async function getIncentives() {
  return apiCall("/incentives");
}

async function createIncentive(incentiveData) {
  return apiCall("/incentives", {
    method: "POST",
    body: JSON.stringify(incentiveData)
  });
}

// Stations API
async function getStations() {
  return apiCall("/stations");
}

async function createStation(stationData) {
  return apiCall("/stations", {
    method: "POST",
    body: JSON.stringify(stationData)
  });
}

// User API
async function getCurrentUser() {
  return apiCall("/auth/me");
}

// Format date helper
function formatDate(dateString) {
  if (!dateString) return "N/A";
  const date = new Date(dateString);
  return date.toLocaleDateString("fr-FR", {
    year: "numeric",
    month: "long",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit"
  });
}

// Format date short
function formatDateShort(dateString) {
  if (!dateString) return "N/A";
  const date = new Date(dateString);
  return date.toLocaleDateString("fr-FR", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric"
  });
}

// Check if user is authenticated
function isAuthenticated() {
  return !!localStorage.getItem("access_token");
}

// Protect pages (call this on dashboard pages)
function requireAuth() {
  if (!isAuthenticated()) {
    window.location.href = "index.html";
  }
}

// Get user role
function getUserRole() {
  return localStorage.getItem("user_role") || "passenger";
}

// Check if user is admin
function isAdmin() {
  return getUserRole() === "admin";
}
