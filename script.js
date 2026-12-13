
document.addEventListener('DOMContentLoaded', () => {

    // 1. Initialize Lucide Icons
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }


    // 2. Load Dashboard Data from Flask API
    async function loadDashboardData() {

        try {

            const response = await fetch('/api/dashboard');

            if (!response.ok) {
                throw new Error('Failed to load dashboard data');
            }

            const result = await response.json();

            if (result.status !== 'success') {
                throw new Error(result.message || 'API Error');
            }


            // Total Devices
            const totalDevices = document.getElementById('total-devices');

            if (totalDevices) {
                totalDevices.textContent = result.total_devices;
            }


            // Average Temperature
            const avgTemperature = document.getElementById('avg-temperature');

            if (avgTemperature) {
                avgTemperature.textContent =
                    result.avg_temperature !== null
                        ? `${result.avg_temperature}°C`
                        : '--°C';
            }


            // Detected Anomalies
            const activeAlerts = document.getElementById('active-alerts');

            if (activeAlerts) {
                activeAlerts.textContent = result.active_alerts;
            }


            // Sidebar Alerts Badge
            const alertsBadge = document.getElementById('alerts-badge');

            if (alertsBadge) {
                alertsBadge.textContent = result.active_alerts;
            }


            // Recent AI Alerts
            updateRecentAlerts(result.recent_alerts);


            // Temperature Chart
            updateTemperatureChart(result.temperature_trend);


            // Update Lab Temperature
            const labTemperature = document.getElementById('lab-temperature');

            if (labTemperature) {
                labTemperature.textContent =
                    result.avg_temperature !== null
                        ? `${result.avg_temperature}°C`
                        : '--°C';
            }


            console.log('CampusX dashboard data loaded successfully.');

        }

        catch (error) {

            console.error('Dashboard API Error:', error);

            const alertsContainer = document.getElementById('recent-ai-alerts');

            if (alertsContainer) {
                alertsContainer.textContent = 'Unable to load AI alerts.';
            }

        }

    }



    // 3. Display Recent AI Alerts
    function updateRecentAlerts(alerts) {

        const alertsContainer = document.getElementById('recent-ai-alerts');

        if (!alertsContainer) return;


        alertsContainer.replaceChildren();


        if (!alerts || alerts.length === 0) {

            const message = document.createElement('p');

            message.textContent = 'No anomalies detected.';

            alertsContainer.appendChild(message);

            return;

        }


        alerts.forEach(alert => {

            const alertItem = document.createElement('div');

            alertItem.className = 'recent-alert-item red-border';


            const icon = document.createElement('i');

            icon.setAttribute('data-lucide', 'alert-circle');

            icon.className = 'alert-icon red-text';


            const content = document.createElement('div');

            content.className = 'alert-content';


            const topLine = document.createElement('div');

            topLine.className = 'alert-top-line';


            const title = document.createElement('strong');

            title.textContent = `${alert.device_id} - AI Anomaly`;


            const time = document.createElement('span');

            time.className = 'time-str';

            time.textContent = alert.timestamp
                ? new Date(alert.timestamp).toLocaleString()
                : 'Unknown time';


            const description = document.createElement('p');

            description.textContent =
                `${alert.anomaly_type || 'AI detected anomaly'} | Score: ${alert.anomaly_score !== null && alert.anomaly_score !== undefined
                    ? Number(alert.anomaly_score).toFixed(4)
                    : 'N/A'
                }`;


            topLine.append(title, time);

            content.append(topLine, description);

            alertItem.append(icon, content);

            alertsContainer.appendChild(alertItem);

        });


        // Reinitialize Lucide Icons
        if (typeof lucide !== 'undefined') {
            lucide.createIcons();
        }

    }



    // 4. Temperature Chart
    let temperatureChart = null;


    function updateTemperatureChart(trend) {

        const chartCanvas = document.getElementById('dashboardTrendChart');

        if (!chartCanvas || typeof Chart === 'undefined' || !trend) {
            return;
        }


        const ctx = chartCanvas.getContext('2d');


        const gradient = ctx.createLinearGradient(0, 0, 0, 160);

        gradient.addColorStop(0, 'rgba(56, 189, 248, 0.35)');

        gradient.addColorStop(1, 'rgba(56, 189, 248, 0)');


        const labels = trend.map(item => item.time);

        const temperatures = trend.map(item => item.temperature);


        if (temperatureChart) {
            temperatureChart.destroy();
        }


        temperatureChart = new Chart(ctx, {

            type: 'line',

            data: {

                labels: labels,

                datasets: [{

                    label: 'Temperature (°C)',

                    data: temperatures,

                    borderColor: '#38bdf8',

                    borderWidth: 2,

                    backgroundColor: gradient,

                    fill: true,

                    tension: 0.4,

                    pointRadius: 3,

                    pointBackgroundColor: '#38bdf8'

                }]

            },


            options: {

                responsive: true,

                maintainAspectRatio: false,

                plugins: {

                    legend: {
                        display: false
                    }

                },


                scales: {

                    x: {

                        grid: {
                            color: '#21262d'
                        },

                        ticks: {

                            color: '#8b949e',

                            font: {
                                size: 9
                            }

                        }

                    },


                    y: {

                        grid: {
                            color: '#21262d'
                        },

                        ticks: {

                            color: '#8b949e',

                            font: {
                                size: 9
                            }

                        }

                    }

                }

            }

        });

    }



    // 5. Device Page Filter Tabs
    const tabPills = document.querySelectorAll('.tab-pill');

    tabPills.forEach(pill => {

        pill.addEventListener('click', () => {

            tabPills.forEach(item => {
                item.classList.remove('active');
            });

            pill.classList.add('active');

        });

    });



    // 6. Fan Power Button
    const fanBtn = document.querySelector('.fan-power-btn');

    if (fanBtn) {

        fanBtn.addEventListener('click', () => {

            fanBtn.classList.toggle('active');

            const fanIcon = fanBtn.querySelector('svg');

            if (fanIcon) {

                fanIcon.classList.toggle(
                    'spin-icon',
                    fanBtn.classList.contains('active')
                );

            }

        });

    }



    // 7. Lab Dropdown
    const labSelect = document.getElementById('lab-select-dropdown');

    const labTitleBanner = document.querySelector('.banner-title-group h2');


    if (labSelect && labTitleBanner) {

        labSelect.addEventListener('change', (event) => {

            const selectedLabText =
                event.target.options[event.target.selectedIndex].text;


            labTitleBanner.textContent = selectedLabText + ' Overview';

        });

    }



    // 8. Login Form
    const loginForm = document.getElementById('login-form');

    if (loginForm) {

        loginForm.addEventListener('submit', (event) => {

            event.preventDefault();

            window.location.href = 'index.html';

        });

    }


    // 8.5 Load Alerts Page Data
    async function loadAlertsPage() {
        const tableBody = document.getElementById('alerts-table-body');

        // Run only on the Alerts page
        if (!tableBody) return;

        try {
            const response = await fetch('/api/alerts');

            if (!response.ok) {
                throw new Error('Failed to load alerts');
            }

            const result = await response.json();

            if (result.status !== 'success') {
                throw new Error(result.message || 'API Error');
            }

            tableBody.replaceChildren();

            const alerts = result.alerts || [];

            const totalBadge = document.getElementById('alerts-total-badge');

            // Update anomaly type KPI cards
            const typeCounts = result.type_counts || {};

            const humidityCount = document.getElementById('humidity-alerts-count');
            const temperatureCount = document.getElementById('temperature-alerts-count');
            const powerCount = document.getElementById('power-alerts-count');
            const airflowCount = document.getElementById('airflow-alerts-count');

            if (humidityCount) {
                humidityCount.textContent = typeCounts['High Humidity'] || 0;
            }

            if (temperatureCount) {
                temperatureCount.textContent = typeCounts['High Temperature'] || 0;
            }

            if (powerCount) {
                powerCount.textContent = typeCounts['Power Surge'] || 0;
            }

            if (airflowCount) {
                airflowCount.textContent = typeCounts['Low Airflow'] || 0;
            }

            if (totalBadge) {
                totalBadge.textContent =
                    `${result.total_alerts} AI DETECTIONS`;
            }

            if (alerts.length === 0) {
                const row = document.createElement('tr');
                const cell = document.createElement('td');
                cell.colSpan = 6;
                cell.textContent = 'No AI-detected alerts found.';
                row.appendChild(cell);
                tableBody.appendChild(row);
                return;
            }

            alerts.forEach(alert => {
                const row = document.createElement('tr');

                // Detection label (not a severity classification)
                const detectionCell = document.createElement('td');
                const detectionLabel = document.createElement('span');
                detectionLabel.className = 'severity-pill blue';
                detectionLabel.textContent = 'AI DETECTED';
                detectionCell.appendChild(detectionLabel);

                // Alert name and device
                const nameCell = document.createElement('td');
                const deviceWrapper = document.createElement('div');
                deviceWrapper.className = 'device-cell';

                const deviceInfo = document.createElement('div');
                const alertName = document.createElement('strong');
                alertName.textContent =
                    alert.anomaly_type === 'Normal'
                        ? 'Unclassified AI Detection'
                        : (alert.anomaly_type || 'AI Detection');

                const deviceName = document.createElement('small');
                deviceName.textContent =
                    `${alert.device_id || 'Unknown Device'} (${alert.device_type || 'Unknown'})`;

                deviceInfo.append(alertName, deviceName);
                deviceWrapper.appendChild(deviceInfo);
                nameCell.appendChild(deviceWrapper);

                // Lab location
                const labCell = document.createElement('td');
                labCell.textContent = alert.lab_id || 'Unknown Lab';

                // Description and score
                const descriptionCell = document.createElement('td');
                const description = document.createElement('strong');
                description.textContent =
                    alert.alert_description || 'AI detected an anomaly';

                const score = document.createElement('small');
                score.className = 'text-muted';
                score.textContent =
                    `Anomaly score: ${alert.anomaly_score != null
                        ? Number(alert.anomaly_score).toFixed(5)
                        : 'N/A'
                    }`;

                descriptionCell.append(description, document.createElement('br'), score);

                // Timestamp
                const timeCell = document.createElement('td');
                timeCell.textContent = alert.timestamp
                    ? new Date(alert.timestamp).toLocaleString()
                    : 'Unknown time';

                // Actions
                const actionsCell = document.createElement('td');
                actionsCell.className = 'text-right';
                actionsCell.textContent = '—';

                row.append(
                    detectionCell,
                    nameCell,
                    labCell,
                    descriptionCell,
                    timeCell,
                    actionsCell
                );

                tableBody.appendChild(row);
            });

            console.log('Alerts loaded successfully:', alerts.length);

        } catch (error) {
            console.error('Alerts API Error:', error);

            tableBody.replaceChildren();

            const row = document.createElement('tr');
            const cell = document.createElement('td');
            cell.colSpan = 6;
            cell.textContent = 'Unable to load alerts. Please check the server.';
            row.appendChild(cell);
            tableBody.appendChild(row);
        }
    }

    loadAlertsPage();


    // 9. Start Dashboard
    loadDashboardData();

});
