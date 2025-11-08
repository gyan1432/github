// static/js/scripts.js

/**
 * Fetches weather data from the Flask API endpoint and updates the DOM.
 */
function fetchWeather() {
    const cityInput = document.getElementById('city-input');
    const weatherDisplay = document.getElementById('weather-display');
    const city = cityInput.value.trim();

    if (!city) {
        weatherDisplay.innerHTML = '<p>Please enter a city name.</p>';
        return;
    }

    weatherDisplay.innerHTML = '<p>Fetching weather data...</p>';

    // Use Flask's API endpoint /api/get_weather
    fetch(`/api/get_weather?city=${encodeURIComponent(city)}`)
        .then(response => {
            if (!response.ok) {
                // Throw an error if the HTTP status is not 2xx
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            if (data.success) {
                const w = data.weather;
                // Update the weather-card with fetched data
                weatherDisplay.innerHTML = `
                    <h3>Current Weather in ${w.city}</h3>
                    <div class="temp-large">${Math.round(w.temp)}°C</div>
                    <p>Conditions: <strong>${w.description}</strong></p>
                    <p>Humidity: ${w.humidity}%</p>
                    <p>Wind Speed: ${w.wind_speed} m/s</p>
                `;
            } else {
                weatherDisplay.innerHTML = `<p>Error: ${data.message || 'City not found or API issue.'}</p>`;
            }
        })
        .catch(error => {
            console.error('Fetch error:', error);
            weatherDisplay.innerHTML = '<p>An error occurred while fetching data. Check server logs.</p>';
        });
}