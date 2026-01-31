// DOM Elements
const targetInput = document.getElementById('targetInput');
const loginType = document.getElementById('loginType');
const scanBtn = document.getElementById('scanBtn');
const testAuthBtn = document.getElementById('testAuthBtn');
const btnIcon = document.getElementById('btnIcon');
const btnText = document.getElementById('btnText');
const newScanBtn = document.getElementById('newScanBtn');
const errorMessage = document.getElementById('errorMessage');
const errorText = document.getElementById('errorText');
const authSuccessMessage = document.getElementById('authSuccessMessage');
const authSuccessText = document.getElementById('authSuccessText');
const progressMessage = document.getElementById('progressMessage');
const progressText = document.getElementById('progressText');
const testCoverageSection = document.getElementById('testCoverageSection');
const resultsSection = document.getElementById('resultsSection');
const resultsContainer = document.getElementById('resultsContainer');
const downloadBtn = document.getElementById('downloadBtn');
const enableOWASP = document.getElementById('enableOWASP');

// Auth field containers
const formLoginFields = document.getElementById('formLoginFields');
const basicAuthFields = document.getElementById('basicAuthFields');
const bearerTokenFields = document.getElementById('bearerTokenFields');
const customHeaderFields = document.getElementById('customHeaderFields');

// Test names for progress display
const networkTestNames = [
    'Reconnaissance',
    'Port Scanning',
    'Service Detection',
    'Vulnerability Scanning'
];

const webTestNames = [
    'Rate Limiting',
    'Throttling',
    'CSP Headers',
    'Server Disclosure',
    'Hard-coded Secrets',
    'WAF Detection'
];

const owaspTestNames = [
    'SQL Injection',
    'Command Injection',
    'XSS Testing',
    'CSRF Protection',
    'SSRF Testing',
    'XXE Injection',
    'Session Timeout',
    'Open Redirection',
    'Outdated Components',
    'Sensitive Data Exposure',
    'Invalid Characters',
    'Authentication Bypass'
];

// State
let isScanning = false;
let isAuthenticated = false;

// Event Listeners
scanBtn.addEventListener('click', handleScan);
testAuthBtn.addEventListener('click', handleTestAuth);
newScanBtn.addEventListener('click', handleNewScan);
downloadBtn.addEventListener('click', handleDownload);
loginType.addEventListener('change', handleLoginTypeChange);

targetInput.addEventListener('keypress', function(e) {
    if (e.key === 'Enter' && !isScanning) {
        handleScan();
    }
});

// Handle Login Type Change
function handleLoginTypeChange() {
    const type = loginType.value;
    
    // Hide all auth fields
    formLoginFields.style.display = 'none';
    basicAuthFields.style.display = 'none';
    bearerTokenFields.style.display = 'none';
    customHeaderFields.style.display = 'none';
    testAuthBtn.style.display = 'none';
    
    // Reset authentication state
    isAuthenticated = false;
    hideAuthSuccess();
    
    // Show relevant fields
    switch(type) {
        case 'form':
            formLoginFields.style.display = 'block';
            testAuthBtn.style.display = 'inline-flex';
            break;
        case 'basic':
            basicAuthFields.style.display = 'block';
            testAuthBtn.style.display = 'inline-flex';
            break;
        case 'bearer':
            bearerTokenFields.style.display = 'block';
            testAuthBtn.style.display = 'inline-flex';
            break;
        case 'custom':
            customHeaderFields.style.display = 'block';
            testAuthBtn.style.display = 'inline-flex';
            break;
        case 'none':
            // No additional fields needed
            break;
    }
}

// Handle Test Authentication
async function handleTestAuth() {
    const target = targetInput.value.trim();
    const type = loginType.value;
    
    if (!target) {
        showError('Please enter a target URL first');
        return;
    }
    
    if (type === 'none') {
        showError('Please select an authentication method');
        return;
    }
    
    hideError();
    hideAuthSuccess();
    showProgress('🔐 Testing authentication...');
    
    try {
        const authData = collectAuthData();
        
        const response = await fetch('/test-auth', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                target: target,
                auth_type: type,
                auth_data: authData
            }),
        });
        
        const data = await response.json();
        
        hideProgress();
        
        if (data.status === 'success') {
            isAuthenticated = true;
            showAuthSuccess('✅ Authentication successful! You can now start the scan.');
        } else {
            isAuthenticated = false;
            showError(data.message || 'Authentication failed. Please check your credentials.');
        }
        
    } catch (error) {
        hideProgress();
        isAuthenticated = false;
        showError('Authentication test failed: ' + error.message);
    }
}

// Collect Authentication Data
function collectAuthData() {
    const type = loginType.value;
    let authData = {};
    
    switch(type) {
        case 'form':
            authData = {
                login_url: document.getElementById('loginUrl').value,
                username_field: document.getElementById('usernameField').value,
                password_field: document.getElementById('passwordField').value,
                username: document.getElementById('username').value,
                password: document.getElementById('password').value,
                success_indicator: document.getElementById('successIndicator').value
            };
            break;
        case 'basic':
            authData = {
                username: document.getElementById('basicUsername').value,
                password: document.getElementById('basicPassword').value
            };
            break;
        case 'bearer':
            authData = {
                token: document.getElementById('bearerToken').value
            };
            break;
        case 'custom':
            try {
                authData = {
                    headers: JSON.parse(document.getElementById('customHeaders').value)
                };
            } catch (e) {
                throw new Error('Invalid JSON format for custom headers');
            }
            break;
    }
    
    return authData;
}

// Handle Scan
async function handleScan() {
    const target = targetInput.value.trim();
    const type = loginType.value;
    const owaspEnabled = enableOWASP.checked;
    
    if (!target) {
        showError('Please enter a valid target URL or IP address');
        return;
    }
    
    // Check if authentication is required
    if (type !== 'none' && owaspEnabled && !isAuthenticated) {
        showError('⚠️ Please test authentication first before starting the scan. Click "Test Authentication" button.');
        return;
    }
    
    // Reset UI
    hideError();
    hideAuthSuccess();
    hideResults();
    isScanning = true;
    updateScanButton(true);
    
    try {
        // Build test list based on configuration
        let testList = [...networkTestNames];
        
        // Show progress for network tests
        for (let i = 0; i < networkTestNames.length; i++) {
            showProgress(`🔍 Network Test: ${networkTestNames[i]}...`);
            await sleep(200);
        }
        
        // Show progress for web tests
        for (let i = 0; i < webTestNames.length; i++) {
            showProgress(`🌐 Web Test: ${webTestNames[i]}...`);
            await sleep(200);
        }
        
        // Show progress for OWASP tests if enabled and authenticated
        if (owaspEnabled && (type === 'none' || isAuthenticated)) {
            for (let i = 0; i < owaspTestNames.length; i++) {
                showProgress(`🛡️ OWASP Test: ${owaspTestNames[i]}...`);
                await sleep(200);
            }
        }
        
        // Make API call
        showProgress('⚙️ Generating comprehensive report...');
        
        const requestData = {
            target: target,
            auth_type: type,
            owasp_enabled: owaspEnabled
        };
        
        // Add auth data if authenticated
        if (type !== 'none' && isAuthenticated) {
            requestData.auth_data = collectAuthData();
        }
        
        const response = await fetch('/scan', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestData),
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            showProgress('✅ Scan completed successfully!');
            await sleep(500);
            displayResults(data.results);
            newScanBtn.style.display = 'block';
        } else {
            showError(data.message || 'Scan failed. Please try again.');
        }
        
    } catch (error) {
        showError('Network error: ' + error.message);
    } finally {
        isScanning = false;
        updateScanButton(false);
    }
}

// Handle New Scan
function handleNewScan() {
    targetInput.value = '';
    loginType.value = 'none';
    enableOWASP.checked = true;
    isAuthenticated = false;
    hideError();
    hideProgress();
    hideAuthSuccess();
    hideResults();
    newScanBtn.style.display = 'none';
    testAuthBtn.style.display = 'none';
    formLoginFields.style.display = 'none';
    basicAuthFields.style.display = 'none';
    bearerTokenFields.style.display = 'none';
    customHeaderFields.style.display = 'none';
    testCoverageSection.style.display = 'block';
    
    // Clear all input fields
    document.querySelectorAll('.input-field').forEach(field => {
        if (field.tagName === 'SELECT') {
            field.selectedIndex = 0;
        } else {
            field.value = '';
        }
    });
    
    targetInput.focus();
}

// Handle Download
function handleDownload() {
    window.location.href = '/download';
}

// Update Scan Button
function updateScanButton(scanning) {
    if (scanning) {
        scanBtn.disabled = true;
        testAuthBtn.disabled = true;
        targetInput.disabled = true;
        loginType.disabled = true;
        btnIcon.textContent = '⏳';
        btnText.textContent = 'Scanning...';
        scanBtn.style.opacity = '0.7';
    } else {
        scanBtn.disabled = false;
        testAuthBtn.disabled = false;
        targetInput.disabled = false;
        loginType.disabled = false;
        btnIcon.textContent = '🔍';
        btnText.textContent = 'Start Comprehensive Scan';
        scanBtn.style.opacity = '1';
    }
}

// Show/Hide Functions
function showError(message) {
    errorText.textContent = message;
    errorMessage.style.display = 'flex';
    hideProgress();
    hideAuthSuccess();
}

function hideError() {
    errorMessage.style.display = 'none';
}

function showAuthSuccess(message) {
    authSuccessText.textContent = message;
    authSuccessMessage.style.display = 'flex';
    hideError();
}

function hideAuthSuccess() {
    authSuccessMessage.style.display = 'none';
}

function showProgress(message) {
    progressText.textContent = message;
    progressMessage.style.display = 'flex';
    hideError();
    hideAuthSuccess();
}

function hideProgress() {
    progressMessage.style.display = 'none';
}

function hideResults() {
    resultsSection.style.display = 'none';
    resultsContainer.innerHTML = '';
}

// Display Results
function displayResults(results) {
    if (!results || results.length === 0) {
        showError('No results to display');
        return;
    }
    
    // Hide test coverage
    testCoverageSection.style.display = 'none';
    hideProgress();
    
    // Check if it's a web application
    const webAppDetection = results.find(r => r.Test === 'Web Application Detection');
    const isWebApp = !webAppDetection || webAppDetection.Status !== 'Complete';
    
    // Group results by status
    const grouped = {
        vulnerable: [],
        secure: [],
        info: [],
        error: []
    };
    
    results.forEach(result => {
        const status = result.Status ? result.Status.toLowerCase() : 'info';
        if (status === 'vulnerable') {
            grouped.vulnerable.push(result);
        } else if (status === 'secure') {
            grouped.secure.push(result);
        } else if (status === 'error') {
            grouped.error.push(result);
        } else {
            grouped.info.push(result);
        }
    });
    
    // Build HTML
    let html = '';
    
    // Add authentication notice if applicable
    if (loginType.value !== 'none' && isAuthenticated) {
        html += `
            <div style="background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%); padding: 20px; border-radius: 10px; margin-bottom: 20px; border-left: 5px solid #10b981;">
                <h3 style="color: #065f46; margin: 0 0 10px 0; font-size: 1.3rem;">
                    🔐 Authenticated Scan Performed
                </h3>
                <p style="color: #047857; margin: 0; line-height: 1.6;">
                    <strong>Scan completed with authentication.</strong> All network, web application, and OWASP Top 10 security tests were performed using the provided credentials.
                </p>
            </div>
        `;
    }
    
    // Add notice if not a web application
    if (!isWebApp && webAppDetection) {
        html += `
            <div style="background: linear-gradient(135deg, #fef3c7 0%, #fcd34d 100%); padding: 20px; border-radius: 10px; margin-bottom: 20px; border-left: 5px solid #f59e0b;">
                <h3 style="color: #92400e; margin: 0 0 10px 0; font-size: 1.3rem;">
                    ℹ️ Network-Only Scan Performed
                </h3>
                <p style="color: #78350f; margin: 0; line-height: 1.6;">
                    <strong>Target is not a web application.</strong> Only network-level security tests were conducted (DNS, Port Scanning, Service Detection, Vulnerability Scanning). 
                    Web application and OWASP security tests were skipped as the target does not expose HTTP/HTTPS services.
                </p>
            </div>
        `;
    }
    
    // Vulnerabilities first
    if (grouped.vulnerable.length > 0) {
        html += '<h3 style="color: #dc2626; margin-bottom: 15px; font-size: 1.3rem;">⚠️ Vulnerabilities Found (' + grouped.vulnerable.length + ')</h3>';
        grouped.vulnerable.forEach(result => {
            html += createResultItem(result);
        });
    }
    
    // Secure findings
    if (grouped.secure.length > 0) {
        html += '<h3 style="color: #059669; margin: 25px 0 15px 0; font-size: 1.3rem;">✅ Secure Configurations (' + grouped.secure.length + ')</h3>';
        grouped.secure.forEach(result => {
            html += createResultItem(result);
        });
    }
    
    // Informational
    if (grouped.info.length > 0) {
        html += '<h3 style="color: #3b82f6; margin: 25px 0 15px 0; font-size: 1.3rem;">ℹ️ Informational (' + grouped.info.length + ')</h3>';
        grouped.info.forEach(result => {
            html += createResultItem(result);
        });
    }
    
    // Errors
    if (grouped.error.length > 0) {
        html += '<h3 style="color: #6b7280; margin: 25px 0 15px 0; font-size: 1.3rem;">⚠️ Test Errors (' + grouped.error.length + ')</h3>';
        grouped.error.forEach(result => {
            html += createResultItem(result);
        });
    }
    
    resultsContainer.innerHTML = html;
    resultsSection.style.display = 'block';
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// Create Result Item HTML with expandable details
function createResultItem(result) {
    const severityClass = getSeverityClass(result.Severity);
    const statusClass = getStatusClass(result.Status);
    const statusIcon = getStatusIcon(result.Status);
    const itemId = `result-${Math.random().toString(36).substr(2, 9)}`;
    const status = result.Status || 'Unknown';
    
    // Only show expandable details for Vulnerable status
    const isVulnerable = status.toLowerCase() === 'vulnerable';
    
    if (!isVulnerable) {
        // Simple card without expandable details for non-vulnerable items
        return `
            <div class="result-item ${severityClass}">
                <div class="result-content">
                    <div class="result-test">
                        ${getTestIcon(result.Severity)} ${result.Test || 'Unknown Test'}
                        <span class="badge status-badge ${statusClass}">${statusIcon} ${status}</span>
                    </div>
                    <div class="result-finding">${result.Finding || 'No details available'}</div>
                </div>
                <div class="badge">${result.Severity || 'Info'}</div>
            </div>
        `;
    }
    
    // Expandable card for vulnerable items
    const resolutionSteps = result['Resolution Steps'] || 'No resolution steps available';
    const stepsList = resolutionSteps.split('\n')
        .filter(step => step.trim())
        .map(step => `<li>${step.trim()}</li>`)
        .join('');
    
    return `
        <div class="result-item ${severityClass}" onclick="toggleDetails('${itemId}')">
            <div class="result-content">
                <div class="result-test">
                    ${getTestIcon(result.Severity)} ${result.Test || 'Unknown Test'}
                    <span class="badge status-badge ${statusClass}">${statusIcon} ${status}</span>
                    <span class="expand-icon" id="icon-${itemId}">▼</span>
                </div>
                <div class="result-finding">${result.Finding || 'No details available'}</div>
                
                <!-- Expandable Details Section (Only for Vulnerable) -->
                <div class="result-details" id="${itemId}" style="display: none;">
                    <div class="detail-section">
                        <div class="detail-header">
                            <span class="detail-icon">🎯</span>
                            <strong>Vulnerable Path:</strong>
                        </div>
                        <div class="detail-content">
                            ${result['Vulnerable Path'] || 'N/A'}
                        </div>
                    </div>
                    
                    <div class="detail-section">
                        <div class="detail-header">
                            <span class="detail-icon">💊</span>
                            <strong>Remediation:</strong>
                        </div>
                        <div class="detail-content">
                            ${result.Remediation || 'No remediation information available'}
                        </div>
                    </div>
                    
                    <div class="detail-section">
                        <div class="detail-header">
                            <span class="detail-icon">🔧</span>
                            <strong>Resolution Steps:</strong>
                        </div>
                        <div class="detail-content">
                            <ol class="resolution-steps">
                                ${stepsList}
                            </ol>
                        </div>
                    </div>
                    
                    <div class="detail-actions">
                        <button class="btn-copy" onclick="copyDetails(event, '${itemId}')">
                            📋 Copy All Details
                        </button>
                    </div>
                </div>
            </div>
            <div class="badge">${result.Severity || 'Info'}</div>
        </div>
    `;
}

// Get Severity Class
function getSeverityClass(severity) {
    const classes = {
        'Critical': 'severity-critical',
        'High': 'severity-high',
        'Medium': 'severity-medium',
        'Low': 'severity-low',
        'Info': 'severity-info'
    };
    return classes[severity] || 'severity-info';
}

// Get Status Class
function getStatusClass(status) {
    const classes = {
        'Vulnerable': 'status-vulnerable',
        'Secure': 'status-secure',
        'Error': 'status-error',
        'Complete': 'status-complete'
    };
    return classes[status] || 'status-complete';
}

// Get Status Icon
function getStatusIcon(status) {
    const icons = {
        'Vulnerable': '🔴',
        'Secure': '🟢',
        'Error': '⚠️',
        'Complete': '✓'
    };
    return icons[status] || '○';
}

// Get Test Icon
function getTestIcon(severity) {
    const icons = {
        'Critical': '🔥',
        'High': '⚠️',
        'Medium': '⚡',
        'Low': '💡',
        'Info': 'ℹ️'
    };
    return icons[severity] || 'ℹ️';
}

// Helper: Sleep function
function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

// Toggle Details Expansion
function toggleDetails(detailId) {
    const detailElement = document.getElementById(detailId);
    const iconElement = document.getElementById(`icon-${detailId}`);
    
    if (detailElement.style.display === 'none') {
        detailElement.style.display = 'block';
        iconElement.textContent = '▲';
        iconElement.style.transform = 'rotate(180deg)';
    } else {
        detailElement.style.display = 'none';
        iconElement.textContent = '▼';
        iconElement.style.transform = 'rotate(0deg)';
    }
}

// Copy Details to Clipboard
function copyDetails(event, detailId) {
    event.stopPropagation(); // Prevent toggle when clicking copy button
    
    const detailElement = document.getElementById(detailId);
    const resultItem = detailElement.closest('.result-item');
    
    // Extract all details
    const test = resultItem.querySelector('.result-test').textContent.trim();
    const finding = resultItem.querySelector('.result-finding').textContent.trim();
    const severity = resultItem.querySelector('.badge:last-child').textContent.trim();
    
    const sections = detailElement.querySelectorAll('.detail-section');
    let detailsText = `═══════════════════════════════════════════════════════\n`;
    detailsText += `TEST: ${test}\n`;
    detailsText += `SEVERITY: ${severity}\n`;
    detailsText += `═══════════════════════════════════════════════════════\n\n`;
    detailsText += `FINDING:\n${finding}\n\n`;
    
    sections.forEach(section => {
        const header = section.querySelector('.detail-header strong').textContent;
        const content = section.querySelector('.detail-content').textContent.trim();
        detailsText += `${header}\n${content}\n\n`;
    });
    
    detailsText += `═══════════════════════════════════════════════════════\n`;
    
    // Copy to clipboard
    navigator.clipboard.writeText(detailsText).then(() => {
        // Show success feedback
        const btn = event.target;
        const originalText = btn.textContent;
        btn.textContent = '✅ Copied!';
        btn.style.background = '#10b981';
        
        setTimeout(() => {
            btn.textContent = originalText;
            btn.style.background = '';
        }, 2000);
    }).catch(err => {
        console.error('Failed to copy:', err);
        alert('Failed to copy to clipboard');
    });
}

// Initialize
window.addEventListener('DOMContentLoaded', function() {
    console.log('VAPT Scanner Pro initialized');
    targetInput.focus();
});