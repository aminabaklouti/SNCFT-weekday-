// dashboard.js - Main dashboard logic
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
    showError("Erreur lors du chargement du dashboard");
  }
}

// Load user information
async function loadUserInfo() {
  try {
    const userEmail = localStorage.getItem("user_email");
    const userRole = localStorage.getItem("user_role");

    if (userEmail && userRole) {
      document.getElementById("userName").textContent = userEmail;
      document.getElementById("userRole").textContent = userRole;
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
    document.getElementById("totalTrips").textContent = data.stats.total_trips || 0;
    document.getElementById("weekdayTrips").textContent = data.stats.weekday_trips || 0;
    document.getElementById("rewardsCount").textContent = data.stats.rewards_count || 0;

    // Update user info
    if (data.user) {
      document.getElementById("userName").textContent = data.user.email;
      document.getElementById("userRole").textContent = data.user.role;
    }

    // Display recent trips
    displayRecentTrips(data.recent_trips || []);

    // Display recent rewards
    displayRecentRewards(data.rewards || []);

  } catch (error) {
    console.error("Error loading dashboard data:", error);
    showError("Erreur lors du chargement des données");
  }
}

// Display recent trips
function displayRecentTrips(trips) {
  const container = document.getElementById("recentTrips");
  
  if (!trips || trips.length === 0) {
    container.innerHTML = '<p class="loading-text">Aucun trajet trouvé</p>';
    return;
  }

  container.innerHTML = trips.map(trip => `
    <div class="trip-item">
      <div class="trip-header">
        <span class="trip-number">🚆 Train ${trip.train_number || "N/A"}</span>
        <span class="trip-badge ${trip.is_weekday ? 'weekday' : 'weekend'}">
          ${trip.is_weekday ? '✓ Semaine' : '⊗ Weekend'}
        </span>
      </div>
      <p class="trip-meta">Déclaré le ${formatDate(trip.declared_at)}</p>
    </div>
  `).join('');
}

// Display recent rewards
function displayRecentRewards(rewards) {
  const container = document.getElementById("recentRewards");
  
  if (!rewards || rewards.length === 0) {
    container.innerHTML = '<p class="loading-text">Aucune récompense</p>';
    return;
  }

  container.innerHTML = rewards.map(reward => `
    <div class="reward-item">
      <div class="trip-header">
        <span class="trip-number">🎁 Récompense</span>
        <span class="reward-amount">+10 pts</span>
      </div>
      <p class="trip-meta">Accordée le ${formatDate(reward.granted_at)}</p>
    </div>
  `).join('');
}

// Load all trips (for trips view)
async function loadAllTrips() {
  try {
    const data = await getDashboardData();
    const container = document.getElementById("allTrips");

    if (!data || !data.recent_trips || data.recent_trips.length === 0) {
      container.innerHTML = '<p class="loading-text">Aucun trajet trouvé</p>';
      return;
    }

    // For now, showing recent trips. You could add a separate endpoint for all trips
    container.innerHTML = data.recent_trips.map(trip => `
      <div class="trip-item">
        <div class="trip-header">
          <span class="trip-number">🚆 Train ${trip.train_number || "N/A"}</span>
          <span class="trip-badge ${trip.is_weekday ? 'weekday' : 'weekend'}">
            ${trip.is_weekday ? '✓ Semaine' : '⊗ Weekend'}
          </span>
        </div>
        <p class="trip-meta">
          <strong>ID:</strong> ${trip.id}<br>
          <strong>Déclaré:</strong> ${formatDate(trip.declared_at)}
        </p>
      </div>
    `).join('');
  } catch (error) {
    console.error("Error loading all trips:", error);
  }
}

// Load all rewards (for rewards view)
async function loadAllRewards() {
  try {
    const rewards = await getRewardEvents();
    const container = document.getElementById("allRewards");

    if (!rewards || rewards.length === 0) {
      container.innerHTML = '<p class="loading-text">Aucune récompense trouvée</p>';
      return;
    }

    container.innerHTML = rewards.map(reward => `
      <div class="reward-item">
        <div class="trip-header">
          <span class="trip-number">🎁 Récompense</span>
          <span class="reward-amount">+10 pts</span>
        </div>
        <p class="trip-meta">
          <strong>ID:</strong> ${reward.id}<br>
          <strong>Trajet:</strong> ${reward.user_trip_id}<br>
          <strong>Accordée:</strong> ${formatDate(reward.granted_at)}
        </p>
      </div>
    `).join('');
  } catch (error) {
    console.error("Error loading all rewards:", error);
    document.getElementById("allRewards").innerHTML = 
      '<p class="loading-text">Erreur lors du chargement</p>';
  }
}

// Load active offers
async function loadOffers() {
  try {
    const offers = await getActiveOffers();
    const container = document.getElementById("activeOffers");

    if (!container) return; // Container might not exist on current view

    if (!offers || offers.length === 0) {
      container.innerHTML = '<p class="loading-text">Aucune offre active</p>';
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
          <strong>Valide:</strong> ${formatDateShort(offer.valid_from)} - ${formatDateShort(offer.valid_to)}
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
      
      // Update active nav item
      navItems.forEach(nav => nav.classList.remove('active'));
      item.classList.add('active');
      
      // Get view to show
      const viewName = item.getAttribute('data-view');
      showView(viewName);
    });
  });
}

// Show specific view
function showView(viewName) {
  // Hide all views
  document.querySelectorAll('.content-view').forEach(view => {
    view.classList.remove('active');
  });

  // Update page title
  const titles = {
    overview: 'Tableau de bord',
    trips: 'Mes trajets',
    rewards: 'Récompenses',
    offers: 'Offres actives',
    declare: 'Déclarer un trajet'
  };

  document.getElementById('pageTitle').textContent = titles[viewName] || 'Dashboard';

  // Show selected view
  const viewId = viewName + 'View';
  const viewElement = document.getElementById(viewId);
  
  if (viewElement) {
    viewElement.classList.add('active');
    
    // Load data for specific views
    switch(viewName) {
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
        // trips.js will handle this
        break;
    }
  }
}

// Refresh all data
async function refreshData() {
  const btn = document.querySelector('.btn-icon');
  btn.style.transform = 'rotate(360deg)';
  
  await loadDashboardData();
  
  setTimeout(() => {
    btn.style.transform = 'rotate(0deg)';
  }, 300);
}

// Show error message
function showError(message) {
  // You could implement a toast notification here
  console.error(message);
  alert(message);
}

// Show success message
function showSuccess(message) {
  // You could implement a toast notification here
  console.log(message);
  alert(message);
}

// Fonction de déconnexion (globale pour être appelée depuis le HTML)
window.logout = async function() {
  const token = localStorage.getItem("access_token");
  
  if (token) {
    try {
      // Appeler l'endpoint de logout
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

  // Nettoyer le localStorage
  localStorage.removeItem("access_token");
  localStorage.removeItem("refresh_token");
  localStorage.removeItem("user_email");
  localStorage.removeItem("user_role");

  // Rediriger vers la page de login
  window.location.href = "index.html";
}