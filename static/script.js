/**
 * Industrial Equipment Failure & Maintenance Profiler
 * Frontend Controller Script
 */

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('prediction-form');
    const predictBtn = document.getElementById('predict-btn');
    const resultPlaceholder = document.getElementById('result-placeholder');
    const resultContent = document.getElementById('result-content');
    
    // Result elements
    const statusBanner = document.getElementById('status-banner');
    const statusSymbol = document.getElementById('status-symbol');
    const statusTitle = document.getElementById('status-title');
    const probValue = document.getElementById('prob-value');
    const probBarFill = document.getElementById('prob-bar-fill');
    const detailDecision = document.getElementById('detail-decision');
    const recommendationText = document.getElementById('recommendation-text');

    // Preset Example Buttons
    const btnPreset1 = document.getElementById('btn-preset-1');
    const btnPreset2 = document.getElementById('btn-preset-2');
    const btnPreset3 = document.getElementById('btn-preset-3');
    const btnPresetReset = document.getElementById('btn-preset-reset');

    // Populate Example 1 (Dataset sample)
    btnPreset1.addEventListener('click', () => {
        setFormValues({
            type: 'L',
            air_temperature: 298.1,
            process_temperature: 308.6,
            rotational_speed: 1500,
            torque: 40.0,
            tool_wear: 100
        });
    });

    // Populate Example 2 (Dataset sample)
    btnPreset2.addEventListener('click', () => {
        setFormValues({
            type: 'L',
            air_temperature: 298.9,
            process_temperature: 309.1,
            rotational_speed: 2861,
            torque: 4.6,
            tool_wear: 143
        });
    });

    // Populate Example 3 (Dataset sample)
    btnPreset3.addEventListener('click', () => {
        setFormValues({
            type: 'L',
            air_temperature: 298.9,
            process_temperature: 309.0,
            rotational_speed: 1410,
            torque: 65.7,
            tool_wear: 191
        });
    });

    // Reset Form
    btnPresetReset.addEventListener('click', () => {
        setFormValues({
            type: 'L',
            air_temperature: 298.1,
            process_temperature: 308.6,
            rotational_speed: 1500,
            torque: 40.0,
            tool_wear: 100
        });
        resultContent.style.display = 'none';
        resultPlaceholder.style.display = 'flex';
    });

    function setFormValues(data) {
        document.getElementById('type').value = data.type;
        document.getElementById('air_temperature').value = data.air_temperature;
        document.getElementById('process_temperature').value = data.process_temperature;
        document.getElementById('rotational_speed').value = data.rotational_speed;
        document.getElementById('torque').value = data.torque;
        document.getElementById('tool_wear').value = data.tool_wear;
    }

    // Form Submission & Prediction Handler
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        // Extract input values
        const payload = {
            type: document.getElementById('type').value,
            air_temperature: parseFloat(document.getElementById('air_temperature').value),
            process_temperature: parseFloat(document.getElementById('process_temperature').value),
            rotational_speed: parseFloat(document.getElementById('rotational_speed').value),
            torque: parseFloat(document.getElementById('torque').value),
            tool_wear: parseFloat(document.getElementById('tool_wear').value)
        };

        // Basic client-side validation
        if (isNaN(payload.air_temperature) || isNaN(payload.process_temperature) ||
            isNaN(payload.rotational_speed) || isNaN(payload.torque) || isNaN(payload.tool_wear)) {
            alert('Please provide valid numerical numbers for all operational parameters.');
            return;
        }

        // Set Loading UI state
        predictBtn.disabled = true;
        predictBtn.innerHTML = '<span class=\"btn-icon\">⏳</span> Calculating...';

        try {
            const response = await fetch('/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(payload)
            });

            const result = await response.json();

            if (!result.success) {
                alert('Prediction Error: ' + (result.error || 'Server returned an error'));
                return;
            }

            // Display Prediction Results
            resultPlaceholder.style.display = 'none';
            resultContent.style.display = 'flex';

            const probPercent = (result.failure_probability * 100).toFixed(2);
            probValue.textContent = probPercent + '%';

            // Fill Bar
            probBarFill.style.width = Math.min(Math.max(result.failure_probability * 100, 0), 100) + '%';

            if (result.prediction === 1) {
                // Failure Risk Detected (Probability >= 0.40)
                statusBanner.className = 'status-banner danger';
                statusSymbol.textContent = '⚠️';
                statusTitle.textContent = 'FAILURE RISK DETECTED';
                probBarFill.className = 'prob-bar-fill fill-danger';
                detailDecision.textContent = 'Failure Predicted (Class 1)';
            } else {
                // No Immediate Failure Risk (Probability < 0.40)
                statusBanner.className = 'status-banner success';
                statusSymbol.textContent = '✓';
                statusTitle.textContent = 'NO FAILURE RISK DETECTED';
                probBarFill.className = 'prob-bar-fill fill-success';
                detailDecision.textContent = 'No Failure Predicted (Class 0)';
            }

            // Set Case-Study Recommendation
            recommendationText.textContent = result.recommendation;

            // Smooth scroll to result card on mobile screens
            if (window.innerWidth < 960) {
                document.getElementById('result-card').scrollIntoView({ behavior: 'smooth' });
            }

        } catch (err) {
            console.error('Fetch error:', err);
            alert('Network error communicating with the Flask backend. Please ensure the server is running.');
        } finally {
            predictBtn.disabled = false;
            predictBtn.innerHTML = '<span class=\"btn-icon\">⚡</span> PREDICT FAILURE';
        }
    });
});
