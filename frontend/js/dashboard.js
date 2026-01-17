// dashboard.js - Main dashboard logic

// Cache for train trips (used by My Trips if backend doesn't return nested train_trip)
let trainTripsCache = null;

document.addEventListener("DOMContentLoaded", () => {
  // Protect page - require authentication
  requireAuth();

  // Initialize dashboard
  initDashboard();

  // Setup navigation
  setupNavigation();
});

// Initialize dashboard
async function initDashboard() {
  try {
    // Load user info
    await loadUserInfo();

    // Load dashboard data
    await loadDashboardData();

    // Load offers
    await loadOffers();
  } catch (error) {
    console.error("Dashboard initialization error:", error);
    showError("Error loading the dashboard");
  }
}

// Load user information
async function loadUserInfo() {
  try {
    const userEmail = localStorage.getItem("user_email");
    const userRole = localStorage.getItem("user_role");

    if (userEmail && userRole) {
      const userNameEl = document.getElementById("userName");
      const userRoleEl = document.getElementById("userRole");
      if (userNameEl) userNameEl.textContent = userEmail;
      if (userRoleEl) userRoleEl.textContent = userRole;
    }
  } catch (error) {
    console.error("Error loading user info:", error);
  }
}

// Load main dashboard data
async function loadDashboardData() {
  try {
    const data = await getDashboardData();
    if (!data) return;

    // Update stats
    const totalTripsEl = document.getElementById("totalTrips");
    const weekdayTripsEl = document.getElementById("weekdayTrips");
    const rewardsCountEl = document.getElementById("rewardsCount");

    if (totalTripsEl) totalTripsEl.textContent = data.stats.total_trips || 0;
    if (weekdayTripsEl) weekdayTripsEl.textContent = data.stats.weekday_trips || 0;
    if (rewardsCountEl) rewardsCountEl.textContent = data.stats.rewards_count || 0;

    // Update user info
    if (data.user) {
      const userNameEl = document.getElementById("userName");
      const userRoleEl = document.getElementById("userRole");
      if (userNameEl) userNameEl.textContent = data.user.email;
      if (userRoleEl) userRoleEl.textContent = data.user.role;
    }

    // Display recent trips
    displayRecentTrips(data.recent_trips || []);

    // Display recent rewards
    displayRecentRewards(data.rewards || []);
  } catch (error) {
    console.error("Error loading dashboard data:", error);
    showError("Error loading dashboard data");
  }
}

// Display recent trips
function displayRecentTrips(trips) {
  const container = document.getElementById("recentTrips");
  if (!container) return;

  if (!trips || trips.length === 0) {
    container.innerHTML = '<p class="loading-text">No trips found</p>';
    return;
  }

  container.innerHTML = trips.map(trip => `
    <div class="trip-item">
      <div class="trip-header">
        <span class="trip-number">🚆 Train ${trip.train_number || "N/A"}</span>
        <span class="trip-badge ${trip.is_weekday ? 'weekday' : 'weekend'}">
          ${trip.is_weekday ? '✓ Weekday' : '⊗ Weekend'}
        </span>
      </div>
      <p class="trip-meta">Declared on ${formatDate(trip.declared_at)}</p>
    </div>
  `).join('');
}

// Display recent rewards
function displayRecentRewards(rewards) {
  const container = document.getElementById("recentRewards");
  if (!container) return;

  if (!rewards || rewards.length === 0) {
    container.innerHTML = '<p class="loading-text">No rewards</p>';
    return;
  }

  container.innerHTML = rewards.map(reward => `
    <div class="reward-item">
      <div class="trip-header">
        <span class="trip-number">🎁 Reward</span>
        <span class="reward-amount">+10 pts</span>
      </div>
      <p class="trip-meta">Granted on ${formatDate(reward.granted_at)}</p>
    </div>
  `).join('');
}

// ============================================
// ✅ MY TRIPS (All declared trips)
// Works with:
// 1) backend returns nested: ut.train_trip
// 2) backend returns only IDs: ut.train_trip_id -> we fetch /train-trips once
// Requires backend endpoint: GET /api/user-trips
// ============================================
async function loadAllTrips() {
  const container = document.getElementById("allTrips");
  if (!container) return;

  container.innerHTML = '<p class="loading-text">Loading...</p>';

  try {
    const userTrips = await apiCall('/user-trips'); // must exist in backend

    if (!userTrips || userTrips.length === 0) {
      container.innerHTML = '<p class="loading-text">No trips found</p>';
      return;
    }

    // If backend doesn't return nested train_trip, load cache from /train-trips once
    const needsCache = userTrips.some(ut => !ut.train_trip && ut.train_trip_id);
    if (needsCache) {
      await ensureTrainTripsCache();
    }

    container.innerHTML = userTrips.map(ut => {
      const t = ut.train_trip || (trainTripsCache ? trainTripsCache.get(ut.train_trip_id) : null);

      const trainNumber = t?.train_number || "N/A";
      const isWeekday = !!t?.is_weekday;

      const fromName = t?.departure_station?.name || "Unknown";
      const toName = t?.arrival_station?.name || "Unknown";

      const depTime = t?.departure_time ? formatDate(t.departure_time) : null;

      return `
        <div class="trip-item">
          <div class="trip-header">
            <span class="trip-number">🚆 Train ${trainNumber}</span>
            <span class="trip-badge ${isWeekday ? 'weekday' : 'weekend'}">
              ${isWeekday ? '✓ Weekday' : '⊗ Weekend'}
            </span>
          </div>
          <p class="trip-meta">
            <strong>Route:</strong> ${fromName} → ${toName}<br>
            ${depTime ? `<strong>Departure:</strong> ${depTime}<br>` : ''}
            <strong>Declared:</strong> ${formatDate(ut.declared_at)}
          </p>
        </div>
      `;
    }).join('');

  } catch (error) {
    console.error("Error loading all trips:", error);
    container.innerHTML = '<p class="loading-text">Error while loading trips</p>';
  }
}

// Fetch /train-trips once and store in a Map(id -> trip)
async function ensureTrainTripsCache() {
  if (trainTripsCache) return;

  try {
    const trips = await apiCall('/train-trips');
    trainTripsCache = new Map();
    (trips || []).forEach(t => trainTripsCache.set(t.id, t));
  } catch (err) {
    console.error("Failed to build trainTripsCache:", err);
    trainTripsCache = new Map();
  }
}

// Load all rewards (for rewards view)
async function loadAllRewards() {
  try {
    const rewards = await getRewardEvents();
    const container = document.getElementById("allRewards");
    if (!container) return;

    if (!rewards || rewards.length === 0) {
      container.innerHTML = '<p class="loading-text">No rewards found</p>';
      return;
    }

    container.innerHTML = rewards.map(reward => `
      <div class="reward-item">
        <div class="trip-header">
          <span class="trip-number">🎁 Reward</span>
          <span class="reward-amount">+10 pts</span>
        </div>
        <p class="trip-meta">
          <strong>ID:</strong> ${reward.id}<br>
          <strong>Trip:</strong> ${reward.user_trip_id}<br>
          <strong>Granted:</strong> ${formatDate(reward.granted_at)}
        </p>
      </div>
    `).join('');
  } catch (error) {
    console.error("Error loading all rewards:", error);
    const container = document.getElementById("allRewards");
    if (container) container.innerHTML = '<p class="loading-text">Error while loading rewards</p>';
  }
}

// Load active offers
async function loadOffers() {
  try {
    const offers = await getActiveOffers();
    const container = document.getElementById("activeOffers");
    if (!container) return;

    if (!offers || offers.length === 0) {
      container.innerHTML = '<p class="loading-text">No active offers</p>';
      return;
    }

    container.innerHTML = offers.map(offer => `
      <div class="offer-item">
        <div class="trip-header">
          <span class="trip-number">💰 ${offer.title}</span>
          <span class="reward-amount">-${offer.discount_percentage}%</span>
        </div>
        <p class="trip-meta">
          ${offer.description || ''}<br>
          <strong>Valid:</strong> ${formatDateShort(offer.valid_from)} - ${formatDateShort(offer.valid_to)}
        </p>
      </div>
    `).join('');
  } catch (error) {
    console.error("Error loading offers:", error);
  }
}

// Setup navigation between views
function setupNavigation() {
  const navItems = document.querySelectorAll('.nav-item');

  navItems.forEach(item => {
    item.addEventListener('click', (e) => {
      e.preventDefault();

      navItems.forEach(nav => nav.classList.remove('active'));
      item.classList.add('active');

      const viewName = item.getAttribute('data-view');
      showView(viewName);
    });
  });
}

// Show specific view
function showView(viewName) {
  document.querySelectorAll('.content-view').forEach(view => {
    view.classList.remove('active');
  });

  const titles = {
    overview: 'Dashboard',
    trips: 'My Trips',
    rewards: 'Rewards',
    offers: 'Active Offers',
    declare: 'Declare a Trip',
    admin: 'Admin Panel'
  };

  const titleEl = document.getElementById('pageTitle');
  if (titleEl) titleEl.textContent = titles[viewName] || 'Dashboard';

  const viewId = viewName + 'View';
  const viewElement = document.getElementById(viewId);

  if (viewElement) {
    viewElement.classList.add('active');

    switch (viewName) {
      case 'trips':
        loadAllTrips();
        break;
      case 'rewards':
        loadAllRewards();
        break;
      case 'offers':
        loadOffers();
        break;
      case 'declare':
        // trips.js handles declare section
        break;
      case 'overview':
        // already loaded by initDashboard
        break;
    }
  }
}

// Refresh all data
async function refreshData() {
  const btn = document.querySelector('.btn-icon');
  if (btn) btn.style.transform = 'rotate(360deg)';

  await loadDashboardData();

  setTimeout(() => {
    if (btn) btn.style.transform = 'rotate(0deg)';
  }, 300);
}

// Show error message
function showError(message) {
  console.error(message);
  alert(message);
}

// Show success message
function showSuccess(message) {
  console.log(message);
  alert(message);
}

// Global logout (optional, your HTML uses localStorage.clear directly)
window.logout = async function() {
  const token = localStorage.getItem("access_token");

  if (token) {
    try {
      await fetch(`${API_URL}/auth/logout`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`
        }
      });
    } catch (err) {
      console.error("Logout error:", err);
    }
  }

  localStorage.removeItem("access_token");
  localStorage.removeItem("refresh_token");
  localStorage.removeItem("user_email");
  localStorage.removeItem("user_role");

  window.location.href = "index.html";
};
