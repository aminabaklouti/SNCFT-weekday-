// trips.js - Trip declaration and management
document.addEventListener("DOMContentLoaded", () => {
  setupTripDeclaration();
});

// Setup trip declaration form
async function setupTripDeclaration() {
  const form = document.getElementById("declareTripForm");
  const select = document.getElementById("trainTripSelect");
  
  if (!form || !select) return;

  // Load available train trips
  await loadTrainTrips();

  // Handle train selection
  select.addEventListener("change", handleTrainSelection);

  // Handle form submission
  form.addEventListener("submit", handleTripDeclaration);
}

// Load available train trips into select
async function loadTrainTrips() {
  const select = document.getElementById("trainTripSelect");
  
  try {
    const trips = await getAllTrainTrips();
    
    if (!trips || trips.length === 0) {
      select.innerHTML = '<option value="">Aucun trajet disponible</option>';
      return;
    }

    // Sort by departure time
    trips.sort((a, b) => new Date(a.departure_time) - new Date(b.departure_time));

    select.innerHTML = '<option value="">Sélectionnez un trajet...</option>' +
      trips.map(trip => {
        const date = new Date(trip.departure_time);
        const dateStr = date.toLocaleDateString("fr-FR", {
          day: "2-digit",
          month: "2-digit",
          hour: "2-digit",
          minute: "2-digit"
        });
        const weekdayLabel = trip.is_weekday ? '🗓️ Semaine' : '🌴 Weekend';
        
        return `<option value="${trip.id}" 
                  data-train-number="${trip.train_number}"
                  data-departure="${trip.departure_time}"
                  data-departure-station="${trip.departure_station_id}"
                  data-arrival-station="${trip.arrival_station_id}"
                  data-is-weekday="${trip.is_weekday}">
                  Train ${trip.train_number} - ${dateStr} ${weekdayLabel}
                </option>`;
      }).join('');
  } catch (error) {
    console.error("Error loading train trips:", error);
    select.innerHTML = '<option value="">Erreur de chargement</option>';
  }
}

// Handle train selection - show details
function handleTrainSelection(e) {
  const select = e.target;
  const selectedOption = select.options[select.selectedIndex];
  const detailsDiv = document.getElementById("tripDetails");
  
  if (!select.value) {
    detailsDiv.style.display = "none";
    return;
  }

  // Get trip data from option attributes
  const trainNumber = selectedOption.getAttribute("data-train-number");
  const departureTime = selectedOption.getAttribute("data-departure");
  const isWeekday = selectedOption.getAttribute("data-is-weekday") === "true";

  // Update details display
  document.getElementById("detailTrainNumber").textContent = trainNumber;
  document.getElementById("detailDeparture").textContent = formatDate(departureTime);
  document.getElementById("detailArrival").textContent = "Voir détails complets"; // Could enhance this
  document.getElementById("detailWeekday").textContent = isWeekday ? "✓ Trajet en semaine" : "⊗ Trajet weekend";

  // Show details
  detailsDiv.style.display = "block";

  // Hide previous messages
  document.getElementById("declareError").style.display = "none";
  document.getElementById("declareSuccess").style.display = "none";
  document.getElementById("applyRewardSection").style.display = "none";
}

// Handle trip declaration form submission
async function handleTripDeclaration(e) {
  e.preventDefault();

  const form = e.target;
  const select = document.getElementById("trainTripSelect");
  const trainTripId = select.value;
  const submitBtn = form.querySelector('button[type="submit"]');
  const btnText = submitBtn.querySelector('.btn-text');
  const btnLoader = submitBtn.querySelector('.btn-loader');
  const errorDiv = document.getElementById("declareError");
  const successDiv = document.getElementById("declareSuccess");
  const rewardSection = document.getElementById("applyRewardSection");

  if (!trainTripId) {
    showDeclareError("Veuillez sélectionner un trajet");
    return;
  }

  // Clear previous messages
  errorDiv.style.display = "none";
  successDiv.style.display = "none";
  rewardSection.style.display = "none";

  // Show loading state
  submitBtn.disabled = true;
  btnText.style.display = "none";
  btnLoader.style.display = "inline";

  try {
    // Declare the trip
    const result = await declareUserTrip(trainTripId);

    if (!result) {
      throw new Error("Aucune réponse du serveur");
    }

    // Show success message
    successDiv.textContent = "✅ Trajet déclaré avec succès !";
    successDiv.style.display = "block";

    // Check if it's a weekday trip
    const selectedOption = select.options[select.selectedIndex];
    const isWeekday = selectedOption.getAttribute("data-is-weekday") === "true";

    if (isWeekday) {
      // Show reward application section
      rewardSection.style.display = "block";
      
      // Setup reward button
      const rewardBtn = document.getElementById("applyRewardBtn");
      rewardBtn.onclick = () => applyReward(result.id);
    }

    // Reset form after delay
    setTimeout(() => {
      form.reset();
      document.getElementById("tripDetails").style.display = "none";
      successDiv.style.display = "none";
    }, 3000);

  } catch (error) {
    console.error("Error declaring trip:", error);
    showDeclareError(error.message || "Erreur lors de la déclaration du trajet");
  } finally {
    // Reset button state
    submitBtn.disabled = false;
    btnText.style.display = "inline";
    btnLoader.style.display = "none";
  }
}

// Apply reward to a trip
async function applyReward(userTripId) {
  const rewardBtn = document.getElementById("applyRewardBtn");
  const errorDiv = document.getElementById("declareError");
  const rewardSection = document.getElementById("applyRewardSection");

  // Disable button
  rewardBtn.disabled = true;
  rewardBtn.textContent = "⏳ Application en cours...";

  try {
    const result = await applyRewardToTrip(userTripId);

    if (!result) {
      throw new Error("Aucune réponse du serveur");
    }

    // Show success
    rewardSection.innerHTML = `
      <div class="reward-info">
        <p>🎉 Récompense appliquée avec succès !</p>
        <p>Vous avez gagné des points pour ce trajet en semaine.</p>
      </div>
    `;

    // Refresh dashboard data
    if (typeof loadDashboardData === 'function') {
      setTimeout(() => loadDashboardData(), 1000);
    }

  } catch (error) {
    console.error("Error applying reward:", error);
    
    // Show specific error messages
    let errorMessage = "Erreur lors de l'application de la récompense";
    
    if (error.message.includes("already granted")) {
      errorMessage = "Une récompense a déjà été accordée pour ce trajet";
    } else if (error.message.includes("not a weekday")) {
      errorMessage = "Ce trajet n'est pas éligible (pas un jour de semaine)";
    } else if (error.message.includes("No active")) {
      errorMessage = "Aucune offre ou incentive actif actuellement";
    }
    
    showDeclareError(errorMessage);
    
    // Re-enable button
    rewardBtn.disabled = false;
    rewardBtn.textContent = "🎁 Réessayer";
  }
}

// Show error in declare form
function showDeclareError(message) {
  const errorDiv = document.getElementById("declareError");
  errorDiv.textContent = message;
  errorDiv.style.display = "block";
  
  // Hide after 5 seconds
  setTimeout(() => {
    errorDiv.style.display = "none";
  }, 5000);
}
