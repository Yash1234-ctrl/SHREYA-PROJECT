let apiBase = '/api';
const authSection = document.getElementById('auth-section');
const dashboard = document.getElementById('dashboard');
const messageBox = document.getElementById('message-box');
const userNameEl = document.getElementById('user-name');
const logoutButton = document.getElementById('logout-button');
const loginForm = document.getElementById('login-form');
const signupForm = document.getElementById('signup-form');
const tabLogin = document.getElementById('tab-login');
const tabSignup = document.getElementById('tab-signup');
const switchLogin = document.getElementById('switch-login');
const switchSignup = document.getElementById('switch-signup');
const fullReportForm = document.getElementById('full-report-form');
const fullReportResult = document.getElementById('full-report-result');
const locationInput = document.getElementById('location-input');
const weatherButton = document.getElementById('weather-button');
const weatherSummary = document.getElementById('weather-summary');

function showMessage(text, type = 'info') {
    messageBox.textContent = text;
    messageBox.classList.remove('hidden');
    messageBox.style.borderColor = type === 'error' ? '#ff7f7f' : 'rgba(255, 255, 255, 0.1)';
    messageBox.style.background = type === 'error' ? 'rgba(255, 97, 97, 0.12)' : 'rgba(255, 255, 255, 0.04)';
}

function clearMessage() {
    messageBox.textContent = '';
    messageBox.classList.add('hidden');
}

function toggleTab(loginActive) {
    tabLogin.classList.toggle('active', loginActive);
    tabSignup.classList.toggle('active', !loginActive);
    loginForm.classList.toggle('active', loginActive);
    signupForm.classList.toggle('active', !loginActive);
    clearMessage();
}

function getAuthUser() {
    return JSON.parse(localStorage.getItem('farmAIUser') || 'null');
}

function saveAuthUser(user) {
    localStorage.setItem('farmAIUser', JSON.stringify(user));
}

function clearAuthUser() {
    localStorage.removeItem('farmAIUser');
}

function updateUI() {
    const user = getAuthUser();
    if (user) {
        authSection.classList.add('hidden');
        dashboard.classList.remove('hidden');
        userNameEl.textContent = user.username || user.email;
    } else {
        authSection.classList.remove('hidden');
        dashboard.classList.add('hidden');
    }
}

async function postJson(endpoint, payload) {
    const response = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
    });
    const text = await response.text();
    let data;
    try {
        data = JSON.parse(text);
    } catch {
        throw text || 'Request failed';
    }
    if (!response.ok) {
        throw data.detail || data.message || data || 'Request failed';
    }
    return data;
}

async function processLogin(event) {
    event.preventDefault();
    const payload = {
        email: document.getElementById('login-email').value.trim(),
        password: document.getElementById('login-password').value.trim(),
    };
    try {
        const data = await postJson(`${apiBase}/login`, payload);
        saveAuthUser(data);
        updateUI();
        clearMessage();
        showMessage('Login successful. Use the dashboard to get predictions.');
    } catch (error) {
        showMessage(error.toString(), 'error');
    }
}

async function processSignup(event) {
    event.preventDefault();
    const payload = {
        username: document.getElementById('signup-username').value.trim(),
        email: document.getElementById('signup-email').value.trim(),
        password: document.getElementById('signup-password').value.trim(),
    };
    try {
        const data = await postJson(`${apiBase}/signup`, payload);
        saveAuthUser(data);
        updateUI();
        clearMessage();
        showMessage('Account created successfully. Welcome!');
    } catch (error) {
        showMessage(error.toString(), 'error');
    }
}

function autofillWeatherValues(weather) {
    const temperature = Number(weather.temperature) || 0;
    const humidity = Number(weather.humidity) || 0;
    const rainfall = Number(weather.rainfall) || 0;

    document.getElementById('report-temp').value = temperature.toFixed(1);
    document.getElementById('report-humidity').value = humidity.toFixed(0);
    document.getElementById('report-rainfall').value = rainfall.toFixed(1);
}

function renderWeatherSummary(weather) {
    weatherSummary.innerHTML = `
        <strong>${weather.city}</strong>
        <div>${weather.description}</div>
        <div>🌡️ ${weather.temperature.toFixed(1)}°C</div>
        <div>💧 ${weather.humidity}% humidity</div>
        <div>🌧️ ${weather.rainfall.toFixed(1)} mm rainfall</div>
        <div>💨 ${weather.wind_speed.toFixed(1)} m/s wind</div>
    `;
}

async function fetchWeather() {
    const location = locationInput.value.trim();
    if (!location) {
        weatherSummary.innerHTML = '<p class="helper-text">Please enter a location to load weather.</p>';
        return;
    }

    weatherButton.disabled = true;
    weatherButton.textContent = 'Loading...';
    try {
        const weather = await postJson(`${apiBase}/weather`, { location });
        renderWeatherSummary(weather);
        autofillWeatherValues(weather);
        showMessage(`Weather loaded for ${weather.city}.`);
    } catch (error) {
        weatherSummary.innerHTML = '<p class="helper-text">Unable to load weather for that location.</p>';
        showMessage(error.toString(), 'error');
    } finally {
        weatherButton.disabled = false;
        weatherButton.textContent = 'Use Weather';
    }
}

function buildPredictionPayload(form) {
    const payload = {};
    Array.from(form.querySelectorAll('input')).forEach((input) => {
        const rawName = input.id;
        let fieldName = rawName.replace(/^report-/, '');
        if (fieldName === 'temp') {
            fieldName = 'temperature';
        }
        payload[fieldName] = parseFloat(input.value);
    });
    return payload;
}

function setReportLoading(isLoading) {
    const submitButton = fullReportForm.querySelector('button[type="submit"]');
    if (submitButton) {
        submitButton.disabled = isLoading;
        submitButton.textContent = isLoading ? 'Generating...' : 'Generate Recommendation';
    }

    if (isLoading) {
        fullReportResult.innerHTML = `
            <div class="result-loading">
                <div class="spinner"></div>
                <span>Preparing your personalized advisory…</span>
            </div>
        `;
    }
}

function renderFarmReport(report) {
    const crop = report.crop_recommendation?.crop || report.crop_recommendation?.error || 'Unavailable';
    const fertilizer = report.fertilizer_recommendation || {};
    const soil = report.soil_health || {};
    const pest = report.pest_risk || {};
    const actions = (report.action_plan || []).map((item) => `<li>${item}</li>`).join('');
    const insights = (report.insights || []).map((item) => `<li>${item}</li>`).join('');

    fullReportResult.innerHTML = `
        <div class="report-grid">
            <div class="report-card">
                <strong>Crop Recommendation</strong>
                <div class="metric-pill">${crop}</div>
                <p class="helper-text">Best crop for the given soil and weather profile.</p>
            </div>
            <div class="report-card">
                <strong>Fertilizer Recommendation</strong>
                <div class="metric-pill">${fertilizer.suggested_quantity ?? 'N/A'} ${fertilizer.unit || 'kg/ha'}</div>
                <p class="helper-text">${fertilizer.note || 'Detailed guidance will appear here.'}</p>
                <ul class="detail-list">${(fertilizer.details || []).map((item) => `<li>${item}</li>`).join('')}</ul>
            </div>
            <div class="report-card">
                <strong>Soil Health</strong>
                <div class="metric-pill">Score ${soil.score ?? 'N/A'} • ${soil.label || 'Pending'}</div>
                <p class="helper-text">A practical score for current fertility and balance.</p>
            </div>
            <div class="report-card">
                <strong>Pest Risk</strong>
                <div class="metric-pill">${pest.severity || 'Low'} • ${pest.risk_percentage ?? 'N/A'}%</div>
                <p class="helper-text">${pest.likely_pest ? `Likely pest: ${pest.likely_pest}` : 'Pest risk will appear here.'}</p>
                <p class="helper-text">${pest.solution || ''}</p>
            </div>
            <div class="report-card">
                <strong>Action Plan</strong>
                <ul class="detail-list">${actions}</ul>
            </div>
        </div>
        <div class="report-card">
            <strong>Insights</strong>
            <ul class="detail-list">${insights}</ul>
        </div>
    `;
}

async function handleFullReport(event) {
    event.preventDefault();
    const payload = buildPredictionPayload(event.target);
    setReportLoading(true);
    try {
        const data = await postJson(`${apiBase}/farm-report`, payload);
        renderFarmReport(data);
    } catch (error) {
        fullReportResult.innerHTML = `<strong>Error</strong><span>${error}</span>`;
    } finally {
        setReportLoading(false);
    }
}

function logout() {
    clearAuthUser();
    updateUI();
    showMessage('You have been logged out.');
}

loginForm.addEventListener('submit', processLogin);
signupForm.addEventListener('submit', processSignup);
logoutButton.addEventListener('click', logout);
tabLogin.addEventListener('click', () => toggleTab(true));
tabSignup.addEventListener('click', () => toggleTab(false));
switchLogin.addEventListener('click', () => toggleTab(true));
switchSignup.addEventListener('click', () => toggleTab(false));
weatherButton.addEventListener('click', fetchWeather);
locationInput.addEventListener('keydown', (event) => {
    if (event.key === 'Enter') {
        event.preventDefault();
        fetchWeather();
    }
});
fullReportForm.addEventListener('submit', handleFullReport);

async function loadConfig() {
    try {
        const response = await fetch(`${apiBase}/config`);
        if (response.ok) {
            const config = await response.json();
            apiBase = config.apiBase || apiBase;
        }
    } catch (error) {
        console.warn('Unable to load API config, using default', error);
    }
}

loadConfig().then(() => {
    updateUI();
}).catch((error) => {
    console.error('Could not initialize API base path:', error);
    updateUI();
});
