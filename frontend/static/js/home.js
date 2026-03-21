/* ============================================================
   DENTALCARE PRO - HOME PAGE JAVASCRIPT
   ============================================================ */

console.log('🚀 JavaScript loaded successfully');

const DOM = {
    uploadAreaMain: document.getElementById('uploadAreaMain'),
    fileInputMain: document.getElementById('fileInputMain'),
    browseBtnMain: document.getElementById('browseBtnMain'),
    resultsModal: document.getElementById('resultsModal'),
    closeModal: document.getElementById('closeModal'),
    loadingOverlay: document.getElementById('loadingOverlay'),
    modalOriginalImage: document.getElementById('modalOriginalImage'),
    modalResultImage: document.getElementById('modalResultImage'),
    modalCavityCount: document.getElementById('modalCavityCount'),
    modalAvgConfidence: document.getElementById('modalAvgConfidence'),
    modalProcessingTime: document.getElementById('modalProcessingTime'),
    cavityDetailsList: document.getElementById('cavityDetailsList'),
    patientBirthDateInput: document.getElementById('birth_date'),
    resultPatient: document.getElementById('result_patient'),
    resultBirth: document.getElementById('result_birth'),
    resultGender: document.getElementById('result_gender'),
    resultPhone: document.getElementById('result_phone'),
    resultAddress: document.getElementById('result_address'),
    examDate: document.getElementById('examDate'),
    downloadReportBtn: document.getElementById('downloadReportBtn'),
    toast: document.getElementById('toast'),
    // Patient form
    patientForm: document.getElementById('patientForm'),
    patientNameInput: document.getElementById('patientName'),
    patientGenderInput: document.getElementById('patientGender'),
    patientPhoneInput: document.getElementById('patientPhone'),
    patientAddressInput: document.getElementById('patientAddress'),
    patientHistorySearchInput: document.getElementById('patientHistorySearchInput'),
    patientHistorySearchBtn: document.getElementById('patientHistorySearchBtn'),
    patientHistoryReloadBtn: document.getElementById('patientHistoryReloadBtn'),
    patientHistoryResults: document.getElementById('patientHistoryResults')
};

let currentResultData = null;
let analysisHistory = [];
let currentPatientData = null;
let currentOriginalImageBase64 = null;

console.log('📋 DOM object created:', DOM);

document.addEventListener('DOMContentLoaded', function() {
    console.log('📄 DOM Content Loaded');
    initializeEventListeners();
    setExamDate();
    setupLogoutLink();
    // Disable upload area initially
    DOM.uploadAreaMain.style.opacity = '0.5';
    DOM.uploadAreaMain.style.pointerEvents = 'none';
    console.log('🚫 Upload area disabled initially');
});

function setupLogoutLink() {
    const logoutLink = document.querySelector('.logout-link');
    if (!logoutLink) return;

    logoutLink.target = '_top';
    logoutLink.rel = 'noopener noreferrer';
    logoutLink.addEventListener('click', function(event) {
        if (window.location.origin && window.location.origin.includes('.hf.space')) {
            this.href = `${window.location.origin}/logout`;
            return;
        }

        try {
            const frameOrigin = window.location.origin;
            if (frameOrigin && frameOrigin.includes('.hf.space')) {
                event.preventDefault();
                window.open(`${frameOrigin}/logout`, '_top');
            }
        } catch (error) {
            // Ignore cross-origin issues in the Hugging Face embed shell.
        }
    });
}

function initializeEventListeners() {
    console.log('🎧 Setting up event listeners');
    
    // Patient form validation
    console.log('👤 Patient form elements:', {
        name: DOM.patientNameInput,
        birthDate: DOM.patientBirthDateInput,
        gender: DOM.patientGenderInput
    });
    
    DOM.patientNameInput.addEventListener('input', validatePatientForm);
    DOM.patientBirthDateInput.addEventListener('input', validatePatientForm);
    DOM.patientGenderInput.addEventListener('change', validatePatientForm);
    DOM.patientPhoneInput.addEventListener('input', validatePatientForm);
    DOM.patientAddressInput.addEventListener('input', validatePatientForm);
    
    // Initial validation check
    validatePatientForm();
    
    // Upload
    DOM.uploadAreaMain.addEventListener('click', () => DOM.fileInputMain.click());
    DOM.browseBtnMain.addEventListener('click', () => DOM.fileInputMain.click());
    DOM.fileInputMain.addEventListener('change', handleFileSelect);
    
    // Drag and drop
    DOM.uploadAreaMain.addEventListener('dragover', handleDragOver);
    DOM.uploadAreaMain.addEventListener('dragleave', handleDragLeave);
    DOM.uploadAreaMain.addEventListener('drop', handleFileDrop);
    
    // Modal
    DOM.closeModal.addEventListener('click', closeModal);
    window.addEventListener('click', function(event) {
        if (event.target === DOM.resultsModal) {
            closeModal();
        }
    });
    
    // Reports
    DOM.downloadReportBtn.addEventListener('click', downloadReport);
    
    // Navigation links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', function(e) {
            document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
            this.classList.add('active');
        });
    });

    // Patient history filter actions
    DOM.patientHistorySearchBtn.addEventListener('click', function(e) {
        e.preventDefault();
        const query = DOM.patientHistorySearchInput.value.trim();
        searchPatients(query);
    });
    DOM.patientHistoryReloadBtn.addEventListener('click', function(e) {
        e.preventDefault();
        DOM.patientHistorySearchInput.value = '';
        searchPatients('');
    });

    // Start analysis button should scroll smoothly to dashboard, not open new tab
    const startAnalysisBtn = document.getElementById('startAnalysisBtn');
    const dashboardSection = document.getElementById('dashboard');
    if (startAnalysisBtn && dashboardSection) {
        startAnalysisBtn.addEventListener('click', function(e) {
            e.preventDefault();
            dashboardSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        });
    }
    
    console.log('✅ Event listeners initialized');

    // Load patients initially
    searchPatients('');
}

function validatePatientForm() {
    const name = DOM.patientNameInput.value.trim();
    const birthDate = DOM.patientBirthDateInput.value;
    
    console.log('Validating patient form:', { name, birthDate });
    
    const isValid = name && birthDate;
    
    console.log('Form is valid:', isValid);
    
    if (isValid) {
        DOM.uploadAreaMain.style.opacity = '1';
        DOM.uploadAreaMain.style.pointerEvents = 'auto';

        // Calculate age (years) from birth date for backend compatibility
        const birth = new Date(birthDate);
        const today = new Date();
        let age = today.getFullYear() - birth.getFullYear();
        const monthDiff = today.getMonth() - birth.getMonth();
        if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birth.getDate())) {
            age--;
        }
        age = age >= 0 ? age : 0;

        currentPatientData = {
            name: name,
            birth_date: birthDate,
            age: age,
            gender: DOM.patientGenderInput.value,
            phone: DOM.patientPhoneInput.value.trim(),
            address: DOM.patientAddressInput.value.trim()
        };
        console.log('Patient data set:', currentPatientData);
    } else {
        DOM.uploadAreaMain.style.opacity = '0.5';
        DOM.uploadAreaMain.style.pointerEvents = 'none';
        currentPatientData = null;
        console.log('Patient data cleared');
    }
}

function setExamDate() {
    const today = new Date().toISOString().split('T')[0];
    DOM.examDate.value = today;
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
    DOM.uploadAreaMain.classList.add('drag-over');
}

function handleDragLeave(event) {
    event.preventDefault();
    DOM.uploadAreaMain.classList.remove('drag-over');
}

function handleFileDrop(event) {
    event.preventDefault();
    DOM.uploadAreaMain.classList.remove('drag-over');
    
    // Check if patient data is valid
    if (!currentPatientData) {
        showToast('Vui lòng nhập đầy đủ thông tin bệnh nhân trước khi tải ảnh', 'error');
        return;
    }
    
    const file = event.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) {
        processFile(file);
    } else {
        showToast('Vui lòng kéo thả một ảnh', 'error');
    }
}

function processFile(file) {
    console.log('Processing file, currentPatientData:', currentPatientData);
    
    // Check if patient data is valid
    if (!currentPatientData) {
        showToast('Vui lòng nhập đầy đủ thông tin bệnh nhân trước khi tải ảnh', 'error');
        return;
    }
    
    // Validate
    const maxSize = 50 * 1024 * 1024;
    if (file.size > maxSize) {
        showToast('Ảnh quá lớn (max 50MB)', 'error');
        return;
    }
    
    const allowedTypes = ['image/jpeg', 'image/png', 'image/bmp'];
    if (!allowedTypes.includes(file.type)) {
        showToast('Định dạng không hỗ trợ. Vui lòng dùng JPG, PNG, hoặc BMP', 'error');
        return;
    }
    
    // Display preview
    const reader = new FileReader();
    reader.onload = (e) => {
        DOM.modalOriginalImage.src = e.target.result;
        currentOriginalImageBase64 = e.target.result;
    };
    reader.readAsDataURL(file);
    
    // Send prediction
    sendPredictionRequest(file);
}

// ============================================================
// API REQUESTS
// ============================================================

function sendPredictionRequest(file) {
    if (!currentPatientData) {
        showToast('Vui lòng nhập đầy đủ thông tin bệnh nhân trước khi tải ảnh', 'error');
        return;
    }
    
    showLoading(true);
    
    const formData = new FormData();
    formData.append('file', file);
    formData.append('patient_name', currentPatientData.name);
    formData.append('patient_birth_date', currentPatientData.birth_date);
    formData.append('patient_age', currentPatientData.age);
    formData.append('patient_gender', currentPatientData.gender);
    formData.append('patient_phone', currentPatientData.phone);
    formData.append('patient_address', currentPatientData.address);
    
    // Read selected model mode from radio buttons (default 'both')
    try {
        const modeEl = document.querySelector('input[name="modelMode"]:checked');
        const mode = modeEl ? modeEl.value : 'both';
        formData.append('mode', mode);
    } catch (e) {
        formData.append('mode', 'both');
    }
    
    const startTime = performance.now();
    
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
        const endTime = performance.now();
        data.processingTime = (endTime - startTime).toFixed(0);
        data.patientData = currentPatientData;
        handlePredictionResult(data);
    })
    .catch(error => {
        showLoading(false);
        const errorMsg = error.error || error.message || 'Lỗi không xác định';
        showToast(`Phân tích thất bại: ${errorMsg}`, 'error');
    });
}

function handlePredictionResult(data) {
    showLoading(false);
    
    if (data.success) {
        currentResultData = data;
        currentResultData.original_image = currentOriginalImageBase64;
        currentResultData.original_image_path = data.original_image_path || '';
        currentResultData.result_image_path = data.result_image_path || '';
        
        // Display patient info in modal
        document.getElementById('result_patient_id').innerText = data.patient_id || '--';
        document.getElementById('result_analysis_id').innerText = data.analysis_id || '--';
        document.getElementById('result_patient').innerText = currentPatientData?.name || '--';
        document.getElementById('result_birth').innerText = currentPatientData?.birth_date || '--';
        const genderValue = currentPatientData?.gender || '';
        const genderLabel = (() => {
            if (!genderValue) return '--';
            const option = DOM.patientGenderInput.querySelector(`option[value="${genderValue}"]`);
            return option ? option.textContent : genderValue;
        })();

        document.getElementById('result_gender').innerText = genderLabel;
        document.getElementById('result_phone').innerText = currentPatientData?.phone || '--';
        document.getElementById('result_address').innerText = currentPatientData?.address || '--';
        
        // Update modal
        DOM.modalResultImage.src = data.result_image;
        DOM.modalCavityCount.textContent = data.num_cavities || 0;
        
        // Calculate average confidence
        if (data.detections && data.detections.length > 0) {
            const avgConfidence = (
                data.detections.reduce((sum, det) => sum + det.confidence, 0) / 
                data.detections.length * 100
            ).toFixed(1);
            DOM.modalAvgConfidence.textContent = `${avgConfidence}%`;
        } else {
            DOM.modalAvgConfidence.textContent = '--';
        }
        
        DOM.modalProcessingTime.textContent = `${data.processingTime}ms`;
        
        // Display cavity details
        displayCavityDetails(data.detections);
        
        // Add to history
        addToHistory(data);
        searchPatients(DOM.patientHistorySearchInput ? DOM.patientHistorySearchInput.value.trim() : '');
        
        // Show modal
        DOM.resultsModal.classList.add('show');
        
        showToast(`Phát hiện ${data.num_cavities} sâu`, 'success');
    } else {
        showToast(data.error || 'Phân tích thất bại', 'error');
    }
}

function displayCavityDetails(detections) {
    DOM.cavityDetailsList.innerHTML = '';
    
    if (!detections || detections.length === 0) {
        DOM.cavityDetailsList.innerHTML = '<p style="color: #666; text-align: center;">Không phát hiện sâu</p>';
        return;
    }
    
    detections.forEach((detection, index) => {
        const item = document.createElement('div');
        item.className = 'cavity-item';
        
        const confidence = (detection.confidence * 100).toFixed(1);
        const bbox = detection.bbox;
        
        item.innerHTML = `
            <div class="cavity-item-info">
                <strong>Sâu #${index + 1}</strong>
                <span>Vị trí: X [${bbox[0]} - ${bbox[2]}], Y [${bbox[1]} - ${bbox[3]}]</span>
            </div>
            <div class="cavity-confidence">${confidence}%</div>
        `;
        
        DOM.cavityDetailsList.appendChild(item);
    });
}

function addToHistory(data) {
    const record = {
        date: new Date().toLocaleString('vi-VN'),
        patient: currentPatientData?.name || 'N/A',
        patient_id: data.patient_id || '--',
        analysis_id: data.analysis_id || '--',
        cavities: data.num_cavities,
        confidence: data.detections.length > 0
            ? (data.detections.reduce((s, d) => s + d.confidence, 0) / data.detections.length * 100).toFixed(1)
            : 'N/A'
    };
    
    analysisHistory.unshift(record);
}

function renderHistoryFromPatients(patients) {
    if (!DOM.patientHistoryResults) return;

    if (!patients || patients.length === 0) {
        DOM.patientHistoryResults.innerHTML = '<p>Không tìm thấy bệnh nhân theo điều kiện.</p>';
        return;
    }

    const rows = patients.map(p => {
        return `
            <div class="patient-row" style="border-bottom:1px solid #eee;padding:6px 4px; display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <strong>${p.patient_id || '--'}</strong> · ${p.name || '--'}
                    <div style="font-size:12px; color:#777;">${p.gender || '--'} · ${p.age || '--'} tuổi · ${p.phone || '--'}</div>
                </div>
                <button class="btn btn-link" data-patient-id="${p.patient_id || ''}">Xem lịch sử</button>
            </div>
        `;
    }).join('');

    DOM.patientHistoryResults.innerHTML = rows;

    DOM.patientHistoryResults.querySelectorAll('button[data-patient-id]').forEach(btn => {
        btn.addEventListener('click', function() {
            const pid = this.dataset.patientId;
            if (pid) {
                loadPatientById(pid);
                loadPatientHistory(pid);
            }
        });
    });

}

function fillPatientForm(patient) {
    if (!patient) return;
    DOM.patientNameInput.value = patient.name || '';
    DOM.patientGenderInput.value = patient.gender || '';
    DOM.patientPhoneInput.value = patient.phone || '';
    DOM.patientAddressInput.value = patient.address || '';

    if (patient.birth_date) {
        DOM.patientBirthDateInput.value = patient.birth_date;
    }

    currentPatientData = {
        name: patient.name || '',
        birth_date: patient.birth_date || '',
        age: patient.age || '',
        gender: patient.gender || '',
        phone: patient.phone || '',
        address: patient.address || ''
    };
    validatePatientForm();
}

function loadPatientById(patientId) {
    if (!patientId) return;

    fetch(`/api/patients/${encodeURIComponent(patientId)}`)
        .then(res => {
            if (!res.ok) {
                throw new Error('Không tìm thấy bệnh nhân');
            }
            return res.json();
        })
        .then(patient => {
            fillPatientForm(patient);
            showToast(`Đã chọn bệnh nhân: ${patient.name}`, 'success');
            loadPatientHistory(patient.patient_id || patientId);
        })
        .catch(err => {
            console.error(err);
            showToast('Lỗi truy vấn bệnh nhân', 'error');
        });
}

function loadPatientHistory(patientId) {
    if (!patientId) {
        DOM.patientHistoryResults.innerHTML = '<p>Chưa có bệnh nhân được chọn.</p>';
        return;
    }

    fetch(`/api/analyses?patient_id=${encodeURIComponent(patientId)}`)
        .then(res => res.json())
        .then(data => {
            const analyses = Array.isArray(data.analyses) ? data.analyses : [];
            renderPatientHistory(analyses);
        })
        .catch(err => {
            console.error('Lỗi tải history phân tích:', err);
            DOM.patientHistoryResults.innerHTML = '<p>Lỗi khi tải lịch sử bệnh nhân.</p>';
        });
}

function renderPatientHistory(analyses) {
    if (!DOM.patientHistoryResults) return;

    if (!analyses || analyses.length === 0) {
        DOM.patientHistoryResults.innerHTML = '<p>Chưa có lịch sử phân tích cho bệnh nhân này.</p>';
        return;
    }

    const rows = analyses.map(a => {
        const date = a.created_at ? new Date(a.created_at).toLocaleString('vi-VN') : '--';
        const reportUrl = a.report_url || (a.report_filename ? `/api/reports/${encodeURIComponent(a.report_filename)}` : null);
        const reportUrlFromPath = !reportUrl && a.report_path ? `/api/reports/${encodeURIComponent(a.report_path.split(/[\\/]/).pop())}` : null;
        const finalReportUrl = reportUrl || reportUrlFromPath;
        const link = finalReportUrl ? `<a href="${finalReportUrl}" target="_blank" style="color:#007bff;">Xem PDF</a>` : '--';
        const cavityCount = Number(a.cavities || 0);
        const highlightColor = cavityCount > 0 ? 'rgba(255, 90, 90, 0.1)' : 'rgba(90, 255, 90, 0.1)';
        return `
            <div style="border-bottom:1px solid #eee; background:${highlightColor}; padding:6px 0; display:flex; justify-content:space-between; align-items:center;">
                <div style="font-size:13px;font-weight:600;">${a.analysis_id || '--'} - ${date}</div>
                <div style="font-size:12px; color:#555;">Sâu:${cavityCount} | Độ tin:${a.confidence_avg || 0}%</div>
                <div>${link}</div>
            </div>
        `;
    });

    DOM.patientHistoryResults.innerHTML = rows.join('');
}

function searchPatients(query) {
    fetch('/api/patients')
        .then(res => res.json())
        .then(json => {
            let patients = Array.isArray(json.patients) ? json.patients : [];
            if (query && query.trim()) {
                const q = query.trim().toLowerCase();
                patients = patients.filter(p => {
                    const text = `${p.patient_id || ''} ${p.name || ''} ${p.phone || ''}`.toLowerCase();
                    return text.includes(q);
                });
            }
            renderHistoryFromPatients(patients);
        })
        .catch(err => {
            console.error('Error searching patients', err);
            DOM.patientHistoryResults.innerHTML = '<p>Lỗi khi tải danh sách bệnh nhân.</p>';
        });
}

// ============================================================
// MODAL FUNCTIONS
// ============================================================

function closeModal() {
    DOM.resultsModal.classList.remove('show');
}

function downloadReport() {
    if (!currentResultData || !currentPatientData) return;

    const reportData = {
        patient_id: currentResultData.patient_id || '',
        analysis_id: currentResultData.analysis_id || '',
        name: currentPatientData?.name || '',
        birth_date: currentPatientData?.birth_date || currentPatientData?.age || '',
        gender: currentPatientData?.gender || '',
        phone: currentPatientData?.phone || '',
        address: currentPatientData?.address || '',
        patient_data: currentPatientData,
        exam_date: DOM.examDate.value,
        original_image_path: currentResultData.original_image_path || '',
        result_image_path: currentResultData.result_image_path || '',
        original_image: currentOriginalImageBase64,
        result_image: currentResultData.result_image || '',
        cavities: currentResultData.num_cavities || 0,
        confidence_avg: currentResultData.confidence_avg || '',
        detections: currentResultData.detections || [],
        processing_time: currentResultData.processingTime || '--'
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
            throw new Error('Không thể tạo phân tích PDF');
        }
        return response.blob();
    })
    .then(blob => {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;
        a.download = 'dental_report.pdf';
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);

        showToast('Phân tích PDF đã tải xuống thành công!', 'success');
        loadPatientHistory(currentResultData.patient_id || '');
        searchPatients(DOM.patientHistorySearchInput ? DOM.patientHistorySearchInput.value.trim() : '');
    })
    .catch(error => {
        console.error('Error downloading report:', error);
        showToast('Lỗi khi tải phân tích: ' + error.message, 'error');
    });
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
    
    setTimeout(() => {
        DOM.toast.classList.remove('show');
    }, 4000);
}
