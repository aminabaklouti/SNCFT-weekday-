// ============================================
// IMPROVED TRIPS.JS - SMART TRIP SEARCH (FIXED)
// ============================================

let allTrips = [];
let allStations = [];

// ============================================
// LOAD STATIONS FOR FILTERS
// ============================================
async function loadStationsForFilters() {
  try {
    const stations = await apiCall('/stations');
    allStations = stations;

    const departureSelect = document.getElementById('departureStationFilter');
    const arrivalSelect = document.getElementById('arrivalStationFilter');

    if (!departureSelect || !arrivalSelect) return;

    // Clear existing options
    departureSelect.innerHTML = '<option value="">Select departure station...</option>';
    arrivalSelect.innerHTML = '<option value="">Select arrival station...</option>';

    // Populate both selects
    stations.forEach(station => {
      const optionDep = document.createElement('option');
      optionDep.value = station.id;
      optionDep.textContent = `${station.name} (${station.city || 'Tunisia'})`;
      departureSelect.appendChild(optionDep);

      const optionArr = document.createElement('option');
      optionArr.value = station.id;
      optionArr.textContent = `${station.name} (${station.city || 'Tunisia'})`;
      arrivalSelect.appendChild(optionArr);
    });

    console.log(`✅ Loaded ${stations.length} stations for filters`);
  } catch (error) {
    console.error('Error loading stations:', error);
  }
}

// ============================================
// LOAD ALL TRAIN TRIPS (RENAMED ✅)
// ============================================
async function loadAllTrainTrips() {
  try {
    const trips = await apiCall('/train-trips');
    allTrips = trips;
    console.log(`✅ Loaded ${trips.length} trips`);
  } catch (error) {
    console.error('Error loading trips:', error);
  }
}

// ============================================
// HELPERS
// ============================================
function toLocalYYYYMMDD(dateObj) {
  return `${dateObj.getFullYear()}-${String(dateObj.getMonth() + 1).padStart(2, '0')}-${String(dateObj.getDate()).padStart(2, '0')}`;
}

// ============================================
// SEARCH TRIPS BASED ON FILTERS (FIXED ✅)
// ============================================
function searchTrips() {
  const departureStationId = document.getElementById('departureStationFilter').value;
  const arrivalStationId = document.getElementById('arrivalStationFilter').value;
  const dateFilter = document.getElementById('dateFilter').value;

  // Validation
  if (!departureStationId || !arrivalStationId) {
    alert('Please select both departure and arrival stations.');
    return;
  }

  if (departureStationId === arrivalStationId) {
    alert('Departure and arrival stations must be different.');
    return;
  }

  // Filter trips
  const filteredTrips = allTrips.filter(trip => {
    // ✅ Force same type (string) for safety
    const matchesDeparture = String(trip.departure_station_id) === String(departureStationId);
    const matchesArrival = String(trip.arrival_station_id) === String(arrivalStationId);

    let matchesDate = true;
    if (dateFilter) {
      // ✅ Compare date in LOCAL time (avoid UTC shift)
      const d = new Date(trip.departure_time);
      const localDate = toLocalYYYYMMDD(d);
      matchesDate = localDate === dateFilter;
    }

    return matchesDeparture && matchesArrival && matchesDate;
  });

  // Small debug if no results
  if (filteredTrips.length === 0) {
    console.warn("No trips found. Debug:");
    console.warn("Selected departureStationId:", departureStationId);
    console.warn("Selected arrivalStationId:", arrivalStationId);
    console.warn("Selected dateFilter:", dateFilter || "(none)");
    if (allTrips.length > 0) {
      console.warn("Example trip:", allTrips[0]);
      console.warn("Example trip local date:", toLocalYYYYMMDD(new Date(allTrips[0].departure_time)));
    }
  }

  displaySearchResults(filteredTrips);
}

// ============================================
// DISPLAY SEARCH RESULTS
// ============================================
function displaySearchResults(trips) {
  const searchResults = document.getElementById('searchResults');
  const noResults = document.getElementById('noResults');
  const tripsList = document.getElementById('tripsList');
  const resultsCount = document.getElementById('resultsCount');
  const tripDetails = document.getElementById('tripDetails');
  const declareTripForm = document.getElementById('declareTripForm');
  const applyRewardSection = document.getElementById('applyRewardSection');

  // Hide previous selection
  if (tripDetails) tripDetails.style.display = 'none';
  if (declareTripForm) declareTripForm.style.display = 'none';
  if (applyRewardSection) applyRewardSection.style.display = 'none';

  if (trips.length === 0) {
    if (searchResults) searchResults.style.display = 'none';
    if (noResults) noResults.style.display = 'block';
    return;
  }

  if (noResults) noResults.style.display = 'none';
  if (searchResults) searchResults.style.display = 'block';
  if (resultsCount) resultsCount.textContent = trips.length;

  // Sort trips by departure time
  trips.sort((a, b) => new Date(a.departure_time) - new Date(b.departure_time));

  // Build HTML for results
  if (tripsList) {
    tripsList.innerHTML = trips.map(trip => {
      const departureTime = new Date(trip.departure_time);
      const formattedDate = departureTime.toLocaleDateString('en-US', {
        weekday: 'short',
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      });
      const formattedTime = departureTime.toLocaleTimeString('en-US', {
        hour: '2-digit',
        minute: '2-digit'
      });

      const tripType = trip.is_weekday ?
        '<span class="badge badge-weekday">Weekday 📅</span>' :
        '<span class="badge badge-weekend">Weekend</span>';

      return `
        <div class="trip-result-card" onclick="selectTrip('${trip.id}')">
          <div class="trip-result-header">
            <span class="trip-train-number">🚆 Train ${trip.train_number}</span>
            ${tripType}
          </div>
          <div class="trip-result-body">
            <div class="trip-route">
              <span class="station-name">${trip.departure_station?.name || 'Unknown'}</span>
              <span class="route-arrow">→</span>
              <span class="station-name">${trip.arrival_station?.name || 'Unknown'}</span>
            </div>
            <div class="trip-datetime">
              <span class="trip-date">📆 ${formattedDate}</span>
              <span class="trip-time">🕐 ${formattedTime}</span>
            </div>
          </div>
        </div>
      `;
    }).join('');
  }
}

// ============================================
// SELECT A TRIP
// ============================================
function selectTrip(tripId) {
  const trip = allTrips.find(t => t.id === tripId);
  if (!trip) {
    console.error('Trip not found:', tripId);
    return;
  }

  // Store selected trip ID
  const selectedTripInput = document.getElementById('selectedTripId');
  if (selectedTripInput) {
    selectedTripInput.value = tripId;
  }

  // Display trip details
  const departureTime = new Date(trip.departure_time);
  const formattedDateTime = departureTime.toLocaleString('en-US', {
    weekday: 'long',
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });

  const detailTrainNumber = document.getElementById('detailTrainNumber');
  const detailDeparture = document.getElementById('detailDeparture');
  const detailArrival = document.getElementById('detailArrival');
  const detailTime = document.getElementById('detailTime');
  const detailWeekday = document.getElementById('detailWeekday');

  if (detailTrainNumber) detailTrainNumber.textContent = trip.train_number;
  if (detailDeparture) detailDeparture.textContent = trip.departure_station?.name || 'Unknown';
  if (detailArrival) detailArrival.textContent = trip.arrival_station?.name || 'Unknown';
  if (detailTime) detailTime.textContent = formattedDateTime;
  if (detailWeekday) {
    detailWeekday.textContent = trip.is_weekday ?
      '📅 Weekday (Eligible for rewards)' :
      '📅 Weekend';
  }

  // Show details and declaration form
  const tripDetails = document.getElementById('tripDetails');
  const declareTripForm = document.getElementById('declareTripForm');

  if (tripDetails) tripDetails.style.display = 'block';
  if (declareTripForm) declareTripForm.style.display = 'block';

  // Scroll to details
  if (tripDetails) {
    tripDetails.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }

  console.log('Selected trip:', trip);
}

// ============================================
// DECLARE TRIP FORM SUBMISSION
// ============================================
const declareTripFormElement = document.getElementById('declareTripForm');
if (declareTripFormElement) {
  declareTripFormElement.addEventListener('submit', async (e) => {
    e.preventDefault();

    const tripId = document.getElementById('selectedTripId').value;
    if (!tripId) {
      alert('Please select a trip first.');
      return;
    }

    const submitBtn = e.target.querySelector('button[type="submit"]');
    const btnText = submitBtn.querySelector('.btn-text');
    const btnLoader = submitBtn.querySelector('.btn-loader');

    try {
      // Show loading
      btnText.style.display = 'none';
      btnLoader.style.display = 'inline';
      submitBtn.disabled = true;

      const declareError = document.getElementById('declareError');
      const declareSuccess = document.getElementById('declareSuccess');

      if (declareError) declareError.style.display = 'none';
      if (declareSuccess) declareSuccess.style.display = 'none';

      // Declare trip
      const result = await apiCall('/user-trips', {
        method: 'POST',
        body: JSON.stringify({
          train_trip_id: tripId
        })
      });

      // Show success
      if (declareSuccess) {
        declareSuccess.textContent = 'Trip declared successfully! ✅';
        declareSuccess.style.display = 'block';
      }

      // Hide declaration form
      document.getElementById('declareTripForm').style.display = 'none';

      // Show reward section if weekday
      const trip = allTrips.find(t => t.id === tripId);
      const applyRewardSection = document.getElementById('applyRewardSection');
      const rewardEligibilityMessage = document.getElementById('rewardEligibilityMessage');
      const applyRewardBtn = document.getElementById('applyRewardBtn');

      if (trip && trip.is_weekday) {
        if (rewardEligibilityMessage) {
          rewardEligibilityMessage.textContent = 'This trip is eligible for weekday rewards! 🎉';
        }
        if (applyRewardSection) applyRewardSection.style.display = 'block';
        if (applyRewardBtn) {
          applyRewardBtn.style.display = 'block';
          applyRewardBtn.dataset.userTripId = result.id;
        }
      } else {
        if (rewardEligibilityMessage) {
          rewardEligibilityMessage.textContent = 'This is a weekend trip (not eligible for weekday rewards).';
        }
        if (applyRewardSection) applyRewardSection.style.display = 'block';
        if (applyRewardBtn) applyRewardBtn.style.display = 'none';
      }

      // Refresh dashboard stats (your project might not have it, so keep safe)
      if (typeof loadDashboardStats === 'function') {
        loadDashboardStats();
      }
    } catch (error) {
      console.error('Error declaring trip:', error);
      const declareError = document.getElementById('declareError');
      if (declareError) {
        declareError.textContent = error.message || 'Failed to declare trip. Please try again.';
        declareError.style.display = 'block';
      }
    } finally {
      // Reset button
      btnText.style.display = 'inline';
      btnLoader.style.display = 'none';
      submitBtn.disabled = false;
    }
  });
}

// ============================================
// APPLY REWARD BUTTON
// ============================================
const applyRewardBtnElement = document.getElementById('applyRewardBtn');
if (applyRewardBtnElement) {
  applyRewardBtnElement.addEventListener('click', async (e) => {
    const userTripId = e.target.dataset.userTripId;
    if (!userTripId) {
      alert('No trip found to apply reward.');
      return;
    }

    const btn = e.target;
    const originalText = btn.textContent;

    try {
      btn.textContent = '⏳ Applying...';
      btn.disabled = true;

      await apiCall(`/user-trips/${userTripId}/apply-reward`, {
        method: 'POST'
      });

      btn.textContent = '✅ Reward Applied!';
      btn.classList.add('btn-success');

      const declareSuccess = document.getElementById('declareSuccess');
      if (declareSuccess) {
        declareSuccess.textContent = `Reward applied successfully! 🎉`;
        declareSuccess.style.display = 'block';
      }

      if (typeof loadDashboardStats === 'function') {
        loadDashboardStats();
      }

      setTimeout(() => {
        btn.style.display = 'none';
      }, 2000);
    } catch (error) {
      console.error('Error applying reward:', error);
      btn.textContent = originalText;
      btn.disabled = false;
      alert(error.message || 'Failed to apply reward. It may have already been applied.');
    }
  });
}

// ============================================
// INITIALIZE ON PAGE LOAD
// ============================================
async function initializeTripSearch() {
  console.log('🚆 Initializing trip search...');

  if (document.readyState === 'loading') {
    await new Promise(resolve => {
      document.addEventListener('DOMContentLoaded', resolve);
    });
  }

  await loadStationsForFilters();
  await loadAllTrainTrips();

  console.log('✅ Trip search initialized!');
  console.log(`📍 Stations: ${allStations.length}`);
  console.log(`🚆 Trips: ${allTrips.length}`);
}

initializeTripSearch();

// ============================================
// EXPOSE FUNCTIONS GLOBALLY
// ============================================
window.searchTrips = searchTrips;
window.selectTrip = selectTrip;
