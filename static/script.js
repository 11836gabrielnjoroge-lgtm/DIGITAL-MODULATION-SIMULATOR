// Global state
let simulationChart = null;

// Run simulation
async function runSimulation() {
    const parameters = {
        num_bits: document.getElementById('num_bits').value,
        bit_rate: document.getElementById('bit_rate').value,
        carrier_freq: document.getElementById('carrier_freq').value,
        sampling_rate: document.getElementById('sampling_rate').value,
        snr_db: document.getElementById('snr_db').value,
        freq_shift: document.getElementById('freq_shift').value,
        modulation_type: document.getElementById('modulation_type').value
    };

    // Validation
    if (parseInt(parameters.sampling_rate) < parseInt(parameters.carrier_freq) * 2) {
        showError('Sampling rate must be at least 2× Carrier Frequency');
        return;
    }

    showLoading(true);
    hideError();

    try {
        // Run simulation
        const response = await fetch('/api/simulate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(parameters)
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Simulation failed');
        }

        const results = await response.json();
        displayResults(results);

        // Generate and display plot
        const plotResponse = await fetch('/api/plot', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                modulation_type: parameters.modulation_type
            })
        });

        if (plotResponse.ok) {
            const plotData = await plotResponse.json();
            displayPlot(plotData.plot);
        }

    } catch (error) {
        showError('Error: ' + error.message);
        console.error('Simulation error:', error);
    } finally {
        showLoading(false);
    }
}

// Display simulation results
function displayResults(results) {
    const resultsContainer = document.getElementById('results-container');
    const resultsGrid = document.getElementById('results-grid');
    
    resultsGrid.innerHTML = '';

    const simulations = results.simulations;
    const modulationTypes = ['ASK', 'FSK', 'PSK'];

    for (const modType of modulationTypes) {
        if (modType in simulations) {
            const sim = simulations[modType];
            const ber = sim.ber;
            const errors = sim.errors;
            const errorPercentage = sim.error_percentage;

            const card = document.createElement('div');
            card.className = `result-card ${modType.toLowerCase()}`;
            card.innerHTML = `
                <h4>${modType} Modulation</h4>
                <div class="result-metric">
                    <span class="result-metric-label">BER:</span>
                    <span class="result-metric-value ber-value">${ber.toFixed(6)}</span>
                </div>
                <div class="result-metric">
                    <span class="result-metric-label">Bit Errors:</span>
                    <span class="result-metric-value">${errors}</span>
                </div>
                <div class="result-metric">
                    <span class="result-metric-label">Error %:</span>
                    <span class="result-metric-value">${errorPercentage.toFixed(4)}%</span>
                </div>
                <div class="result-metric">
                    <span class="result-metric-label">Total Bits:</span>
                    <span class="result-metric-value">${results.configuration.num_bits}</span>
                </div>
                <div class="result-metric">
                    <span class="result-metric-label">SNR:</span>
                    <span class="result-metric-value">${results.configuration.snr_db.toFixed(2)} dB</span>
                </div>
            `;
            resultsGrid.appendChild(card);
        }
    }

    resultsContainer.style.display = 'block';
}

// Display plot image
function displayPlot(base64Image) {
    const plotContainer = document.getElementById('plot-container');
    const plotImage = document.getElementById('plot-image');
    
    plotImage.src = 'data:image/png;base64,' + base64Image;
    plotContainer.style.display = 'block';
}

// Generate SNR comparison
async function generateComparison() {
    const parameters = {
        num_bits: document.getElementById('num_bits').value,
        bit_rate: document.getElementById('bit_rate').value,
        carrier_freq: document.getElementById('carrier_freq').value,
        sampling_rate: document.getElementById('sampling_rate').value,
        freq_shift: document.getElementById('freq_shift').value
    };

    showLoading(true);
    hideError();

    try {
        const response = await fetch('/api/compare-ber', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(parameters)
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Comparison failed');
        }

        const data = await response.json();
        displayComparisonChart(data);

    } catch (error) {
        showError('Error: ' + error.message);
        console.error('Comparison error:', error);
    } finally {
        showLoading(false);
    }
}

// Display comparison chart
function displayComparisonChart(data) {
    const chartContainer = document.getElementById('chart-container');
    chartContainer.style.display = 'block';

    const ctx = document.getElementById('comparisonChart').getContext('2d');

    // Destroy existing chart if any
    if (simulationChart) {
        simulationChart.destroy();
    }

    simulationChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.snr.map(snr => snr.toFixed(1) + ' dB'),
            datasets: [
                {
                    label: 'ASK',
                    data: data.ASK,
                    borderColor: '#FF5722',
                    backgroundColor: 'rgba(255, 87, 34, 0.1)',
                    borderWidth: 2,
                    pointRadius: 5,
                    pointBackgroundColor: '#FF5722',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                    tension: 0.3
                },
                {
                    label: 'FSK',
                    data: data.FSK,
                    borderColor: '#4CAF50',
                    backgroundColor: 'rgba(76, 175, 80, 0.1)',
                    borderWidth: 2,
                    pointRadius: 5,
                    pointBackgroundColor: '#4CAF50',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                    tension: 0.3
                },
                {
                    label: 'PSK',
                    data: data.PSK,
                    borderColor: '#9C27B0',
                    backgroundColor: 'rgba(156, 39, 176, 0.1)',
                    borderWidth: 2,
                    pointRadius: 5,
                    pointBackgroundColor: '#9C27B0',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                    tension: 0.3
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: {
                        font: {
                            size: 12,
                            weight: 'bold'
                        },
                        padding: 15
                    }
                },
                title: {
                    display: true,
                    text: 'Bit Error Rate vs SNR Comparison',
                    font: {
                        size: 14,
                        weight: 'bold'
                    }
                }
            },
            scales: {
                y: {
                    type: 'logarithmic',
                    title: {
                        display: true,
                        text: 'Bit Error Rate (log scale)',
                        font: {
                            weight: 'bold'
                        }
                    },
                    min: 1e-4,
                    max: 1
                },
                x: {
                    title: {
                        display: true,
                        text: 'Signal-to-Noise Ratio (dB)',
                        font: {
                            weight: 'bold'
                        }
                    }
                }
            }
        }
    });
}

// Utility functions
function showLoading(show) {
    document.getElementById('loading').style.display = show ? 'block' : 'none';
}

function showError(message) {
    const errorEl = document.getElementById('error');
    errorEl.textContent = message;
    errorEl.style.display = 'block';
}

function hideError() {
    document.getElementById('error').style.display = 'none';
}

function resetForm() {
    document.getElementById('num_bits').value = '100';
    document.getElementById('bit_rate').value = '1000';
    document.getElementById('carrier_freq').value = '10000';
    document.getElementById('sampling_rate').value = '100000';
    document.getElementById('snr_db').value = '10';
    document.getElementById('freq_shift').value = '5000';
    document.getElementById('modulation_type').value = 'all';

    document.getElementById('results-container').style.display = 'none';
    document.getElementById('plot-container').style.display = 'none';
    document.getElementById('chart-container').style.display = 'none';
    hideError();
    
    if (simulationChart) {
        simulationChart.destroy();
        simulationChart = null;
    }
}

// Keyboard shortcut for running simulation (Enter key)
document.addEventListener('DOMContentLoaded', function() {
    document.addEventListener('keypress', function(event) {
        if (event.key === 'Enter' && event.ctrlKey) {
            runSimulation();
        }
    });
});
