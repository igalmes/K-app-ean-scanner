// K-App EAN Scanner - Frontend Logic

let html5Qrcode = null;
let activeCameraId = null;
let isScanning = false;
let scanThrottleActive = false;
const API_BASE_URL = window.location.origin;

// DOM Elements
const statusPill = document.getElementById('status-pill');
const setupAlert = document.getElementById('setup-alert');
const btnStart = document.getElementById('btn-start');
const btnStop = document.getElementById('btn-stop');
const cameraSelect = document.getElementById('camera-select');
const scannerPlaceholder = document.getElementById('scanner-placeholder');
const laserLine = document.getElementById('laser-line');
const manualForm = document.getElementById('manual-form');
const eanInput = document.getElementById('ean-input');
const statTotal = document.getElementById('stat-total');
const statDestination = document.getElementById('stat-destination');
const historyBody = document.getElementById('history-body');
const btnRefresh = document.getElementById('btn-refresh');
const beepSound = document.getElementById('beep-sound');

// Initialize Lucide Icons
function initIcons() {
    if (window.lucide) {
        window.lucide.createIcons();
    }
}

// On Page Load
document.addEventListener('DOMContentLoaded', () => {
    initIcons();
    checkAPIStatus();
    loadRecentScans();
    setupCameraOptions();

    // Event Listeners
    btnStart.addEventListener('click', startScanning);
    btnStop.addEventListener('click', stopScanning);
    manualForm.addEventListener('submit', handleManualSubmit);
    btnRefresh.addEventListener('click', () => {
        loadRecentScans();
        showToast('Historial actualizado', 'info');
    });
});

// Play scanner beep sound
function playBeep() {
    try {
        // Re-create a synthetic clean beep if the default HTML5 audio element has limitations
        const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        const oscillator = audioCtx.createOscillator();
        const gainNode = audioCtx.createGain();

        oscillator.connect(gainNode);
        gainNode.connect(audioCtx.destination);

        oscillator.type = 'sine';
        oscillator.frequency.setValueAtTime(1000, audioCtx.currentTime); // 1000Hz beep
        gainNode.gain.setValueAtTime(0.1, audioCtx.currentTime);

        oscillator.start();
        oscillator.stop(audioCtx.currentTime + 0.15); // Beep duration 0.15s
    } catch (e) {
        console.warn('Audio play failed:', e);
    }
}

// Check API Connection status
async function checkAPIStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/status`);
        if (!response.ok) throw new Error('Network error');
        
        const data = await response.json();
        
        // Update Status Pill
        statusPill.className = 'status-pill';
        statusPill.innerHTML = '';
        
        if (data.demo_mode) {
            statusPill.classList.add('demo');
            statusPill.innerHTML = `<i data-lucide="alert-circle"></i> <span>Modo Demo</span>`;
            setupAlert.classList.remove('hidden');
            statDestination.textContent = 'Memoria Local';
            statDestination.style.color = 'var(--warning)';
        } else {
            statusPill.classList.add('connected');
            statusPill.innerHTML = `<i data-lucide="check-circle"></i> <span>Google Sheets Conectado</span>`;
            setupAlert.classList.add('hidden');
            statDestination.textContent = 'Google Sheet';
            statDestination.style.color = 'var(--success)';
        }
        
        initIcons();
    } catch (error) {
        console.error('Failed to contact backend API:', error);
        statusPill.className = 'status-pill error';
        statusPill.innerHTML = `<i data-lucide="x-circle"></i> <span>Desconectado</span>`;
        initIcons();
        showToast('Error al conectar con la API del Servidor', 'error');
    }
}

// Populate Camera Select dropdown list
async function setupCameraOptions() {
    try {
        // html5-qrcode requires standard HTTPS or localhost to request camera permission
        const devices = await Html5Qrcode.getCameras();
        
        if (devices && devices.length > 0) {
            cameraSelect.innerHTML = '';
            devices.forEach((device, index) => {
                const option = document.createElement('option');
                option.value = device.id;
                // Add a user friendly label, e.g. Camera 1 (Back)
                let label = device.label || `Cámara ${index + 1}`;
                option.textContent = label;
                cameraSelect.appendChild(option);
            });
            
            cameraSelect.disabled = false;
            activeCameraId = devices[0].id;
            
            // Auto select back camera if available (best for scanning barcodes)
            const backCam = devices.find(device => device.label.toLowerCase().includes('back') || device.label.toLowerCase().includes('trasera'));
            if (backCam) {
                cameraSelect.value = backCam.id;
                activeCameraId = backCam.id;
            }
            
            cameraSelect.addEventListener('change', (e) => {
                activeCameraId = e.target.value;
                if (isScanning) {
                    // Restart scanning with new camera
                    stopScanning().then(() => startScanning());
                }
            });
        } else {
            cameraSelect.innerHTML = '<option value="">No se encontraron cámaras</option>';
            showToast('No se detectaron cámaras en este dispositivo', 'error');
        }
    } catch (err) {
        console.error('Error fetching cameras:', err);
        cameraSelect.innerHTML = '<option value="">Permiso de cámara denegado</option>';
    }
}

// Start Barcode Scanning
async function startScanning() {
    if (!activeCameraId) {
        showToast('Selecciona una cámara válida primero', 'error');
        return;
    }
    
    // Hide placeholder, show stop button
    scannerPlaceholder.classList.add('hidden');
    btnStop.classList.remove('hidden');
    laserLine.classList.add('scanning');
    isScanning = true;

    html5Qrcode = new Html5Qrcode("scanner-reader");
    
    try {
        await html5Qrcode.start(
            activeCameraId,
            {
                fps: 15,
                // Scan box is wider than taller (perfect for EAN barcodes)
                qrbox: (width, height) => {
                    const boxWidth = Math.min(width * 0.85, 340);
                    const boxHeight = Math.min(height * 0.4, 120);
                    return { width: boxWidth, height: boxHeight };
                },
                aspectRatio: 1.333333
            },
            onBarcodeScanned,
            onBarcodeScanFailure
        );
    } catch (err) {
        console.error('Failed to start scanner:', err);
        showToast('Error al iniciar la cámara. Verifique los permisos.', 'error');
        stopScanning();
    }
}

// Stop Barcode Scanning
async function stopScanning() {
    if (html5Qrcode && isScanning) {
        try {
            await html5Qrcode.stop();
        } catch (err) {
            console.error('Error stopping scanner:', err);
        }
    }
    
    html5Qrcode = null;
    isScanning = false;
    
    // UI reset
    scannerPlaceholder.classList.remove('hidden');
    btnStop.classList.add('hidden');
    laserLine.classList.remove('scanning');
}

// Callback when barcode is successfully scanned
function onBarcodeScanned(decodedText, decodedResult) {
    if (scanThrottleActive) return; // Prevent duplicate scanning in rapid succession
    
    // Enable throttle (cooldown)
    scanThrottleActive = true;
    setTimeout(() => {
        scanThrottleActive = false;
    }, 2000); // 2 seconds cooldown
    
    playBeep();
    
    // Send to backend
    saveScannedCode(decodedText);
}

// Silence failure callbacks to avoid console spam (they trigger every frame when no barcode is found)
function onBarcodeScanFailure(error) {
    // console.log(`Barcode scan error: ${error}`);
}

// Save Code to Backend
async function saveScannedCode(ean) {
    // Clean EAN
    const cleanEan = ean.trim();
    if (!cleanEan) return;
    
    // Detect device info
    const ua = navigator.userAgent;
    let deviceName = "Web Browser";
    if (/android/i.test(ua)) deviceName = "Android Mobile";
    else if (/iPad|iPhone|iPod/.test(ua) && !window.MSStream) deviceName = "iOS Mobile";
    else if (/macintosh/i.test(ua)) deviceName = "Mac Device";
    else if (/windows/i.test(ua)) deviceName = "Windows PC";
    else if (/linux/i.test(ua)) deviceName = "Linux PC";
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/scan`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                ean: cleanEan,
                device: deviceName
            })
        });
        
        const data = await response.json();
        
        if (response.ok && data.status === 'success') {
            showToast(`EAN Guardado: ${cleanEan}`, 'success');
            loadRecentScans();
        } else {
            throw new Error(data.detail || 'Failed to save EAN');
        }
    } catch (error) {
        console.error('Error saving scanned code:', error);
        showToast(`Error al guardar: ${error.message}`, 'error');
    }
}

// Handle Manual Form Submission
function handleManualSubmit(e) {
    e.preventDefault();
    const ean = eanInput.value.trim();
    
    if (!ean || isNaN(ean)) {
        showToast('Código EAN inválido', 'error');
        return;
    }
    
    playBeep();
    saveScannedCode(ean);
    eanInput.value = '';
}

// Load Scan History from Backend
async function loadRecentScans() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/scans?limit=15`);
        if (!response.ok) throw new Error('Failed to load history');
        
        const data = await response.json();
        const scans = data.scans || [];
        
        // Update stats counter
        statTotal.textContent = scans.length;
        
        // Render history table
        renderHistoryTable(scans);
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

// Render the history table rows
function renderHistoryTable(scans) {
    if (scans.length === 0) {
        historyBody.innerHTML = `
            <tr>
                <td colspan="3" class="table-empty">
                    <i data-lucide="inbox"></i>
                    <p>No se han registrado códigos aún</p>
                </td>
            </tr>
        `;
        initIcons();
        return;
    }
    
    // Save current top scan ID if table already exists, to apply slide-in animation to new rows
    const firstRowElement = historyBody.querySelector('tr');
    const previousTopEan = firstRowElement && !firstRowElement.querySelector('.table-empty') 
        ? firstRowElement.cells[1].textContent 
        : null;
        
    historyBody.innerHTML = '';
    
    scans.forEach((scan, index) => {
        const row = document.createElement('tr');
        
        // Highlight row if it is the newly added scan
        if (index === 0 && previousTopEan && scan.ean !== previousTopEan) {
            row.className = 'row-new';
        }
        
        row.innerHTML = `
            <td>${scan.timestamp}</td>
            <td style="font-family: monospace; font-weight: 600; letter-spacing: 0.5px;">${scan.ean}</td>
            <td>
                <span class="logo-badge" style="background: rgba(255,255,255,0.05); border: 1px solid var(--border-color); text-transform: none;">
                    ${scan.device}
                </span>
            </td>
        `;
        historyBody.appendChild(row);
    });
    
    initIcons();
}

// Toast notification helper
function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    
    let icon = 'info';
    if (type === 'success') icon = 'check-circle';
    if (type === 'error') icon = 'alert-triangle';
    
    toast.innerHTML = `
        <i data-lucide="${icon}"></i>
        <span>${message}</span>
    `;
    
    container.appendChild(toast);
    initIcons();
    
    // Auto-remove toast
    setTimeout(() => {
        toast.style.animation = 'slideIn 0.3s reverse forwards';
        toast.addEventListener('animationend', () => {
            toast.remove();
        });
    }, 3500);
}
