/* ============================================================
   DENTAL CAVITY DETECTION - MAIN JAVASCRIPT
   ============================================================ */

// Global variables
const DOM = {
    uploadArea: document.getElementById('uploadArea'),
    fileInput: document.getElementById('fileInput'),
    browseBtn: document.getElementById('browseBtn'),
    resultsSection: document.getElementById('resultsSection'),
    loadingOverlay: document.getElementById('loadingOverlay'),
    originalImage: document.getElementById('originalImage'),
    resultImage: document.getElementById('resultImage'),
    cavityCount: document.getElementById('cavityCount'),
    confidenceScore: document.getElementById('confidenceScore'),
    processingTime: document.getElementById('processingTime'),
    cavityDetails: document.getElementById('cavityDetails'),
    toast: document.getElementById('toast'),
    device: document.getElementById('device'),
    modelStatus: document.getElementById('modelStatus'),
    patientInfo: document.getElementById('patientInfo'),
    patientName: document.getElementById('patientName'),
    patientBirthDate: document.getElementById('birth_date'),
    patientAge: document.getElementById('patientAge'),
    patientGender: document.getElementById('patientGender'),
    patientPhone: document.getElementById('patientPhone'),
    patientAddress: document.getElementById('patientAddress'),
    patientSelect: document.getElementById('patientSelect'),
    newPatientBtn: document.getElementById('newPatientBtn'),
    newPatientModal: document.getElementById('newPatientModal'),
    newPatientForm: document.getElementById('newPatientForm'),
    newPatientName: document.getElementById('newPatientName'),
    newPatientAge: document.getElementById('newPatientAge'),
    newPatientGender: document.getElementById('newPatientGender'),
    newPatientPhone: document.getElementById('newPatientPhone'),
    newPatientAddress: document.getElementById('newPatientAddress'),
    cancelPatientBtn: document.getElementById('cancelPatientBtn'),
    savePatientBtn: document.getElementById('savePatientBtn'),
    modalClose: document.querySelector('.modal-close'),
    generateReportBtn: document.getElementById('generateReportBtn')
};

let startTime = 0;
let lastPredictionData = null;

// ============================================================
// INITIALIZATION
// ============================================================

document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    checkModelStatus();
    getDeviceInfo();
    loadPatients();
});

function initializeEventListeners() {
    // Upload area
    DOM.uploadArea.addEventListener('click', () => DOM.fileInput.click());
    DOM.browseBtn.addEventListener('click', () => DOM.fileInput.click());
    
    // File input
    DOM.fileInput.addEventListener('change', handleFileSelect);
    
    // Drag and drop
    DOM.uploadArea.addEventListener('dragover', handleDragOver);
    DOM.uploadArea.addEventListener('dragleave', handleDragLeave);
    DOM.uploadArea.addEventListener('drop', handleFileDrop);
    
    // Patient controls
    DOM.newPatientBtn.addEventListener('click', showNewPatientModal);
    DOM.cancelPatientBtn.addEventListener('click', hideNewPatientModal);
    DOM.savePatientBtn.addEventListener('click', saveNewPatient);
    DOM.modalClose.addEventListener('click', hideNewPatientModal);
    
    // Patient select change
    DOM.patientSelect.addEventListener('change', handlePatientSelect);
    
    // Generate report button
    DOM.generateReportBtn.addEventListener('click', generateReport);
    
    // Close modal on outside click
    DOM.newPatientModal.addEventListener('click', (e) => {
        if (e.target === DOM.newPatientModal) {
            hideNewPatientModal();
        }
    });
}

// ============================================================
// PATIENT MANAGEMENT
// ============================================================

function loadPatients() {
    // For now, we'll load from localStorage or keep it simple
    // In a real app, this would fetch from API
    const patients = JSON.parse(localStorage.getItem('patients') || '[]');
    updatePatientSelect(patients);
}

function updatePatientSelect(patients) {
    DOM.patientSelect.innerHTML = '<option value="">-- Select Existing Patient --</option>';
    
    patients.forEach(patient => {
        const option = document.createElement('option');
        option.value = patient.id;
        option.textContent = `${patient.name} (${patient.age} years old)`;
        DOM.patientSelect.appendChild(option);
    });
}

function showNewPatientModal() {
    DOM.newPatientModal.style.display = 'flex';
    DOM.newPatientName.focus();
}

function hideNewPatientModal() {
    DOM.newPatientModal.style.display = 'none';
    DOM.newPatientForm.reset();
}

function saveNewPatient() {
    const name = DOM.newPatientName.value.trim();
    const age = DOM.newPatientAge.value;
    const gender = DOM.newPatientGender.value;
    
    if (!name || !age || !gender) {
        showToast('Please fill in all required fields', 'error');
        return;
    }
    
    const patientData = {
        name: name,
        age: parseInt(age),
        gender: gender,
        phone: DOM.newPatientPhone.value.trim(),
        address: DOM.newPatientAddress.value.trim()
    };
    
    // Save to API
    fetch('/api/save_patient', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(patientData)
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showToast('Patient saved successfully', 'success');
            hideNewPatientModal();
            
            // Add to local list and select
            const patients = JSON.parse(localStorage.getItem('patients') || '[]');
            patients.push({
                id: data.patient_id,
                name: patientData.name,
                age: patientData.age,
                gender: patientData.gender,
                phone: patientData.phone,
                address: patientData.address
            });
            localStorage.setItem('patients', JSON.stringify(patients));
            updatePatientSelect(patients);
            
            // Auto-select the new patient
            DOM.patientSelect.value = data.patient_id;
            handlePatientSelect(); // Show patient info
        } else {
            showToast('Failed to save patient', 'error');
        }
    })
    .catch(error => {
        console.error('Error saving patient:', error);
        showToast('Error saving patient', 'error');
    });
}

function handlePatientSelect() {
    const selectedPatientId = DOM.patientSelect.value;
    if (selectedPatientId) {
        // Find patient data from localStorage
        const patients = JSON.parse(localStorage.getItem('patients') || '[]');
        const patient = patients.find(p => p.id === selectedPatientId);
        
        if (patient) {
            displaySelectedPatientInfo(patient);
        } else {
            // Try to fetch from API
            fetch(`/api/get_patient/${selectedPatientId}`)
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    displaySelectedPatientInfo(data.patient);
                } else {
                    showToast('Patient not found', 'error');
                    DOM.patientSelect.value = '';
                }
            })
            .catch(error => {
                console.error('Error fetching patient:', error);
                showToast('Error loading patient info', 'error');
                DOM.patientSelect.value = '';
            });
        }
    } else {
        hideSelectedPatientInfo();
    }
}

function displaySelectedPatientInfo(patient) {
    DOM.patientName.textContent = patient.name || '--';
    DOM.patientAge.textContent = patient.age || '--';
    DOM.patientGender.textContent = patient.gender || '--';
    DOM.patientPhone.textContent = patient.phone || '--';
    DOM.patientAddress.textContent = patient.address || '--';
    
    DOM.patientInfo.style.display = 'block';
    DOM.patientInfo.querySelector('h3').textContent = 'Selected Patient Information';
}

function hideSelectedPatientInfo() {
    DOM.patientInfo.style.display = 'none';
}

// ============================================================
// FILE HANDLING
// ============================================================

function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) {
        processFile(file);
    }
}

function handleDragOver(event) {
    event.preventDefault();
    DOM.uploadArea.classList.add('drag-over');
}

function handleDragLeave(event) {
    event.preventDefault();
    DOM.uploadArea.classList.remove('drag-over');
}

function handleFileDrop(event) {
    event.preventDefault();
    DOM.uploadArea.classList.remove('drag-over');
    
    const file = event.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) {
        processFile(file);
    } else {
        showToast('Please drop a valid image file', 'error');
    }
}

function processFile(file) {
    // Validate file size
    const maxSize = 50 * 1024 * 1024; // 50MB
    if (file.size > maxSize) {
        showToast('File size exceeds 50MB limit', 'error');
        return;
    }
    
    // Validate file type
    const allowedTypes = ['image/jpeg', 'image/png', 'image/bmp'];
    if (!allowedTypes.includes(file.type)) {
        showToast('Invalid file type. Please use JPG, PNG, or BMP', 'error');
        return;
    }
    
    // Display preview
    const reader = new FileReader();
    reader.onload = (e) => {
        DOM.originalImage.src = e.target.result;
    };
    reader.readAsDataURL(file);
    
    // Send to backend
    sendPredictionRequest(file);
}

// ============================================================
// API REQUESTS
// ============================================================

function sendPredictionRequest(file) {
    startTime = performance.now();
    
    // Show loading
    showLoading(true);
    DOM.resultsSection.style.display = 'none';
    
    const formData = new FormData();
    formData.append('file', file);
    
    // Add patient ID if selected
    const selectedPatientId = DOM.patientSelect.value;
    if (selectedPatientId) {
        formData.append('patient_id', selectedPatientId);
    }

    // Attach patient fields to prediction request
    formData.append('patient_name', DOM.patientName?.value || '');
    formData.append('patient_birth_date', DOM.patientBirthDate?.value || '');
    formData.append('patient_age', DOM.patientAge?.value || '');
    formData.append('patient_gender', DOM.patientGender?.value || '');
    formData.append('patient_phone', DOM.patientPhone?.value || '');
    formData.append('patient_address', DOM.patientAddress?.value || '');
    
    fetch('/api/predict', {
        method: 'POST',
        body: formData
    })
    .then(response => {
        if (!response.ok) {
            return response.json().then(data => Promise.reject(data));
        }
        return response.json();
    })
    .then(data => {
        handlePredictionResult(data);
    })
    .catch(error => {
        console.error('Error:', error);
        showLoading(false);
        
        const errorMsg = error.error || error.message || 'Unknown error occurred';
        showToast(`Prediction failed: ${errorMsg}`, 'error');
    });
}

function handlePredictionResult(data) {
    const endTime = performance.now();
    const processingTimeMs = (endTime - startTime).toFixed(2);
    
    // Hide loading
    showLoading(false);
    
    // Update results
    if (data.success) {
        // Store prediction data for PDF generation
        lastPredictionData = data;
        
        // Display result image
        if (data.result_image) {
            DOM.resultImage.src = data.result_image;
        }
        
        // Update statistics
        DOM.cavityCount.textContent = data.num_cavities || 0;
        DOM.processingTime.textContent = `${processingTimeMs}ms`;
        
        // Calculate average confidence
        if (data.detections && data.detections.length > 0) {
            const avgConfidence = (
                data.detections.reduce((sum, det) => sum + det.confidence, 0) / 
                data.detections.length
            * 100).toFixed(1);
            DOM.confidenceScore.textContent = `${avgConfidence}%`;
        } else {
            DOM.confidenceScore.textContent = '--';
        }
        
        // Display cavity details
        displayCavityDetails(data.detections);
        
        // Display patient information
        displayPatientInfo(data.patient_data);
        
        // Show results section
        DOM.resultsSection.style.display = 'block';
        
        // Scroll to results
        setTimeout(() => {
            DOM.resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 100);
        
        showToast(`Found ${data.num_cavities} cavity(ies)`, 'success');
    } else {
        showToast(data.error || 'Prediction failed', 'error');
    }
}

function displayPatientInfo(patientData) {
    if (!patientData || (!patientData.name && !patientData.age && !patientData.gender)) {
        // If no patient data from prediction, keep the selected patient info if any
        if (DOM.patientSelect.value) {
            return; // Keep existing display
        }
        DOM.patientInfo.style.display = 'none';
        return;
    }
    
    DOM.patientName.textContent = patientData.name || '--';
    DOM.patientAge.textContent = patientData.age || '--';
    DOM.patientGender.textContent = patientData.gender || '--';
    DOM.patientPhone.textContent = patientData.phone || '--';
    DOM.patientAddress.textContent = patientData.address || '--';
    
    DOM.patientInfo.style.display = 'block';
    DOM.patientInfo.querySelector('h3').textContent = 'Patient Information';
}
    DOM.cavityDetails.innerHTML = '';
    
    if (!detections || detections.length === 0) {
        DOM.cavityDetails.innerHTML = '<p style="color: #666;">No cavities detected</p>';
        return;
    }
    
    detections.forEach((detection, index) => {
        const bbox = detection.bbox;
        const confidence = (detection.confidence * 100).toFixed(1);
        
        const cavityItem = document.createElement('div');
        cavityItem.className = 'cavity-item';
        cavityItem.innerHTML = `
            <div class="cavity-item-header">
                <span class="cavity-item-title">Cavity #${index + 1}</span>
                <span class="cavity-confidence">${confidence}% confidence</span>
            </div>
            <div class="cavity-bbox">
                <strong>Location:</strong> X: ${bbox[0]} - ${bbox[2]}, Y: ${bbox[1]} - ${bbox[3]}
            </div>
            <div class="cavity-bbox">
                <strong>Size:</strong> ${bbox[2] - bbox[0]} × ${bbox[3] - bbox[1]} pixels
            </div>
        `;
        
        DOM.cavityDetails.appendChild(cavityItem);
    });
}

function generateReport() {
    if (!lastPredictionData) {
        showToast('No prediction data available. Please make a prediction first.', 'error');
        return;
    }
    
    showLoading(true);
    
    // Get patient information to include in the report
    const patientName = DOM.patientName?.value || DOM.patientName?.textContent || lastPredictionData.patient_data?.name || 'Unknown';
    const patientBirthDate = DOM.patientBirthDate?.value || lastPredictionData.patient_data?.birth_date || lastPredictionData.patient_data?.age || '';
    const patientGender = DOM.patientGender?.value || DOM.patientGender?.textContent || lastPredictionData.patient_data?.gender || '';
    const patientPhone = DOM.patientPhone?.value || DOM.patientPhone?.textContent || lastPredictionData.patient_data?.phone || '';
    const patientAddress = DOM.patientAddress?.value || DOM.patientAddress?.textContent || lastPredictionData.patient_data?.address || '';
    
    // Prepare report data
    const reportData = {
        name: patientName,
        birth_date: patientBirthDate,
        gender: patientGender,
        phone: patientPhone,
        address: patientAddress,
        exam_date: new Date().toLocaleDateString('vi-VN'),
        original_image_path: lastPredictionData.original_image_path || '',
        result_image_path: lastPredictionData.result_image_path || '',
        original_image: lastPredictionData.original_image || '',
        result_image: lastPredictionData.result_image || '',
        patient_data: {
            name: patientName,
            birth_date: patientBirthDate,
            gender: patientGender,
            phone: patientPhone,
            address: patientAddress
        },
        cavities: lastPredictionData.num_cavities || 0,
        confidence_avg: lastPredictionData.detections && lastPredictionData.detections.length > 0 
            ? (lastPredictionData.detections.reduce((sum, det) => sum + det.confidence, 0) / lastPredictionData.detections.length * 100).toFixed(1)
            : 0,
        processing_time: DOM.processingTime.textContent,
        detections: lastPredictionData.detections || []
    };
    
    fetch('/api/generate_report', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(reportData)
    })
    .then(response => {
        if (!response.ok) {
            return response.json().then(data => Promise.reject(data));
        }
        return response.blob();
    })
    .then(blob => {
        showLoading(false);
        // Create a download link
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `dental_report_${new Date().toISOString().split('T')[0]}.pdf`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
        showToast('Report generated and downloaded successfully!', 'success');
    })
    .catch(error => {
        showLoading(false);
        console.error('Error:', error);
        const errorMsg = error.error || error.message || 'Unknown error occurred';
        showToast(`Report generation failed: ${errorMsg}`, 'error');
    });
}

function checkModelStatus() {
    fetch('/api/health')
    .then(response => response.json())
    .then(data => {
        const statusEl = DOM.modelStatus;
        
        if (data.model_initialized) {
            statusEl.className = 'model-status ready';
            statusEl.innerHTML = '<i class="fas fa-check-circle"></i> Models Ready';
        } else {
            statusEl.className = 'model-status error';
            statusEl.innerHTML = '<i class="fas fa-exclamation-circle"></i> Models Not Loaded';
        }
    })
    .catch(error => {
        console.error('Health check failed:', error);
        const statusEl = DOM.modelStatus;
        statusEl.className = 'model-status error';
        statusEl.innerHTML = '<i class="fas fa-times-circle"></i> Server OK, Models Not Loaded';
    });
}

function getDeviceInfo() {
    fetch('/api/config')
    .then(response => response.json())
    .then(data => {
        const deviceName = data.device === 'cuda' ? 'GPU (CUDA)' : 'CPU';
        DOM.device.textContent = deviceName;
    })
    .catch(error => console.error('Error getting device info:', error));
}

// ============================================================
// UI HELPERS
// ============================================================

function showLoading(show) {
    if (show) {
        DOM.loadingOverlay.style.display = 'flex';
    } else {
        DOM.loadingOverlay.style.display = 'none';
    }
}

function showToast(message, type = 'info') {
    DOM.toast.textContent = message;
    DOM.toast.className = `toast show ${type}`;
    
    // Auto hide after 4 seconds
    setTimeout(() => {
        DOM.toast.classList.remove('show');
    }, 4000);
}

// ============================================================
// KEYBOARD SHORTCUTS
// ============================================================

document.addEventListener('keydown', function(event) {
    // Ctrl/Cmd + U to open file browser
    if ((event.ctrlKey || event.metaKey) && event.key === 'u') {
        event.preventDefault();
        DOM.fileInput.click();
    }
});

// ============================================================
// BROWSER COMPATIBILITY CHECK
// ============================================================

function checkBrowserCompatibility() {
    // Check for required APIs
    if (!window.fetch) {
        alert('Your browser does not support Fetch API. Please use a modern browser.');
        return false;
    }
    
    if (!window.FormData) {
        alert('Your browser does not support FormData. Please use a modern browser.');
        return false;
    }
    
    return true;
}

// Run compatibility check on load
if (!checkBrowserCompatibility()) {
    document.body.innerHTML = '<h1>Please use a modern browser</h1>';
}
