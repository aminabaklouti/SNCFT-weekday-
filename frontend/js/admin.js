// admin.js - Admin panel functionality
document.addEventListener("DOMContentLoaded", () => {
  checkAdminAccess();
  setupAdminForms();
});

// Check if user is admin and show/hide admin nav
function checkAdminAccess() {
  const role = localStorage.getItem("user_role");
  const adminNav = document.getElementById("adminNav");
  
  if (role === "admin" && adminNav) {
    adminNav.style.display = "flex";
  }
}

// Setup all admin forms
function setupAdminForms() {
  setupCreateStationForm();
  setupCreateTripForm();
  setupCreateOfferForm();
  setupCreateIncentiveForm();
}

// Create Station Form
function setupCreateStationForm() {
  const form = document.getElementById("createStationForm");
  if (!form) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    
    const errorDiv = document.getElementById("stationError");
    const successDiv = document.getElementById("stationSuccess");
    const submitBtn = form.querySelector('button[type="submit"]');
    
    errorDiv.textContent = "";
    successDiv.textContent = "";
    submitBtn.disabled = true;

    try {
      const data = {
        name: document.getElementById("stationName").value,
        city: document.getElementById("stationCity").value || null,
        latitude: parseFloat(document.getElementById("stationLat").value),
        longitude: parseFloat(document.getElementById("stationLon").value)
      };

      const result = await apiCall("/stations", {
        method: "POST",
        body: JSON.stringify(data)
      });

      successDiv.textContent = `✅ Gare "${data.name}" créée avec succès !`;
      form.reset();
      
      // Reload stations in trip form
      loadStationsForTripForm();
      
    } catch (error) {
      errorDiv.textContent = error.message || "Erreur lors de la création";
    } finally {
      submitBtn.disabled = false;
    }
  });
}

// Create Train Trip Form
function setupCreateTripForm() {
  const form = document.getElementById("createTripForm");
  if (!form) return;

  // Load stations when admin view is opened
  loadStationsForTripForm();

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    
    const errorDiv = document.getElementById("tripError");
    const successDiv = document.getElementById("tripSuccess");
    const submitBtn = form.querySelector('button[type="submit"]');
    
    errorDiv.textContent = "";
    successDiv.textContent = "";
    submitBtn.disabled = true;

    try {
      const data = {
        train_number: document.getElementById("trainNumber").value,
        departure_time: document.getElementById("departureTime").value,
        is_weekday: document.getElementById("isWeekday").value === "true",
        departure_station_id: document.getElementById("departureStation").value,
        arrival_station_id: document.getElementById("arrivalStation").value
      };

      const result = await apiCall("/train-trips", {
        method: "POST",
        body: JSON.stringify(data)
      });

      successDiv.textContent = `✅ Trajet "${data.train_number}" créé avec succès !`;
      form.reset();
      
    } catch (error) {
      errorDiv.textContent = error.message || "Erreur lors de la création";
    } finally {
      submitBtn.disabled = false;
    }
  });
}

// Load stations for trip form
async function loadStationsForTripForm() {
  try {
    const stations = await getStations();
    
    const departureSelect = document.getElementById("departureStation");
    const arrivalSelect = document.getElementById("arrivalStation");
    
    if (!departureSelect || !arrivalSelect) return;

    const optionsHTML = '<option value="">Sélectionnez une gare</option>' +
      stations.map(s => `<option value="${s.id}">${s.name} (${s.city || 'N/A'})</option>`).join('');
    
    departureSelect.innerHTML = optionsHTML;
    arrivalSelect.innerHTML = optionsHTML;
    
  } catch (error) {
    console.error("Error loading stations:", error);
  }
}

// Create Weekday Offer Form
function setupCreateOfferForm() {
  const form = document.getElementById("createOfferForm");
  if (!form) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    
    const errorDiv = document.getElementById("offerError");
    const successDiv = document.getElementById("offerSuccess");
    const submitBtn = form.querySelector('button[type="submit"]');
    
    errorDiv.textContent = "";
    successDiv.textContent = "";
    submitBtn.disabled = true;

    try {
      const data = {
        title: document.getElementById("offerTitle").value,
        description: document.getElementById("offerDescription").value || null,
        discount_percentage: parseFloat(document.getElementById("offerDiscount").value),
        valid_from: document.getElementById("offerValidFrom").value,
        valid_to: document.getElementById("offerValidTo").value
      };

      const result = await createWeekdayOffer(data);

      successDiv.textContent = `✅ Offre "${data.title}" créée avec succès !`;
      form.reset();
      
    } catch (error) {
      errorDiv.textContent = error.message || "Erreur lors de la création";
    } finally {
      submitBtn.disabled = false;
    }
  });
}

// Create Incentive Form
function setupCreateIncentiveForm() {
  const form = document.getElementById("createIncentiveForm");
  if (!form) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    
    const errorDiv = document.getElementById("incentiveError");
    const successDiv = document.getElementById("incentiveSuccess");
    const submitBtn = form.querySelector('button[type="submit"]');
    
    errorDiv.textContent = "";
    successDiv.textContent = "";
    submitBtn.disabled = true;

    try {
      const data = {
        name: document.getElementById("incentiveName").value,
        condition: document.getElementById("incentiveCondition").value,
        reward_type: document.getElementById("incentiveType").value,
        reward_value: parseFloat(document.getElementById("incentiveValue").value)
      };

      const result = await createIncentive(data);

      successDiv.textContent = `✅ Incentive "${data.name}" créé avec succès !`;
      form.reset();
      
    } catch (error) {
      errorDiv.textContent = error.message || "Erreur lors de la création";
    } finally {
      submitBtn.disabled = false;
    }
  });
}