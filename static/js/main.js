/**
 * Abdi Smart Shop - Main JavaScript File
 * Handles interactive features, real-time updates, and user interface enhancements
 */

// Global variables
let currentUser = null;
let notificationCount = 0;

// Initialize application when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    initializeNotifications();
    initializeFormValidation();
    initializeSearchFeatures();
    initializeTooltips();
    initializeModals();
});

/**
 * Initialize the main application
 */
function initializeApp() {
    console.log('Abdi Smart Shop - Application Initialized');
    
    // Add fade-in animation to main content
    const mainContent = document.querySelector('main');
    if (mainContent) {
        mainContent.classList.add('fade-in');
    }
    
    // Initialize real-time clock
    updateClock();
    setInterval(updateClock, 1000);
    
    // Initialize auto-refresh for dashboard
    if (window.location.pathname === '/' || window.location.pathname.includes('dashboard')) {
        setInterval(refreshDashboardData, 300000); // Refresh every 5 minutes
    }
}

/**
 * Update the current time display
 */
function updateClock() {
    const clockElement = document.getElementById('current-time');
    if (clockElement) {
        const now = new Date();
        const timeString = now.toLocaleTimeString('en-US', {
            timeZone: 'Africa/Nairobi',
            hour12: true
        });
        clockElement.textContent = timeString;
    }
}

/**
 * Initialize notification system
 */
function initializeNotifications() {
    // Check for low stock alerts
    checkLowStockAlerts();
    
    // Setup notification permission
    if ('Notification' in window) {
        if (Notification.permission === 'default') {
            Notification.requestPermission();
        }
    }
}

/**
 * Check for low stock alerts and notify user
 */
function checkLowStockAlerts() {
    fetch('/api/low-stock-check/')
        .then(response => response.json())
        .then(data => {
            if (data.low_stock_count > 0) {
                showNotification(
                    'Low Stock Alert',
                    `${data.low_stock_count} product(s) are running low on stock`,
                    'warning'
                );
                updateNotificationBadge(data.low_stock_count);
            }
        })
        .catch(error => console.error('Error checking low stock:', error));
}

/**
 * Show notification to user
 */
function showNotification(title, message, type = 'info') {
    // Create toast notification
    const toastHtml = `
        <div class="toast align-items-center text-white bg-${type === 'warning' ? 'warning' : type === 'success' ? 'success' : 'primary'} border-0" role="alert">
            <div class="d-flex">
                <div class="toast-body">
                    <strong>${title}</strong><br>${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;
    
    // Add to toast container
    let toastContainer = document.getElementById('toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
        toastContainer.style.zIndex = '1055';
        document.body.appendChild(toastContainer);
    }
    
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    
    // Initialize and show the toast
    const toastElement = toastContainer.lastElementChild;
    const toast = new bootstrap.Toast(toastElement);
    toast.show();
    
    // Browser notification for important alerts
    if (type === 'warning' && Notification.permission === 'granted') {
        new Notification(title, {
            body: message,
            icon: '/static/images/logo.png',
            tag: 'low-stock-alert'
        });
    }
}

/**
 * Update notification badge count
 */
function updateNotificationBadge(count) {
    const badge = document.getElementById('notification-badge');
    if (badge) {
        badge.textContent = count;
        badge.style.display = count > 0 ? 'inline' : 'none';
    }
}

/**
 * Initialize form validation
 */
function initializeFormValidation() {
    const forms = document.querySelectorAll('.needs-validation');
    forms.forEach(form => {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });
    
    // Real-time validation for specific fields
    const priceFields = document.querySelectorAll('input[type="number"][name*="price"]');
    priceFields.forEach(field => {
        field.addEventListener('blur', validatePrice);
    });
    
    const quantityFields = document.querySelectorAll('input[type="number"][name*="quantity"]');
    quantityFields.forEach(field => {
        field.addEventListener('blur', validateQuantity);
    });
}

/**
 * Validate price fields
 */
function validatePrice(event) {
    const field = event.target;
    const value = parseFloat(field.value);
    
    if (value < 0) {
        field.setCustomValidity('Price cannot be negative');
        field.classList.add('is-invalid');
    } else {
        field.setCustomValidity('');
        field.classList.remove('is-invalid');
        field.classList.add('is-valid');
    }
}

/**
 * Validate quantity fields
 */
function validateQuantity(event) {
    const field = event.target;
    const value = parseInt(field.value);
    
    if (value < 0) {
        field.setCustomValidity('Quantity cannot be negative');
        field.classList.add('is-invalid');
    } else if (!Number.isInteger(value)) {
        field.setCustomValidity('Quantity must be a whole number');
        field.classList.add('is-invalid');
    } else {
        field.setCustomValidity('');
        field.classList.remove('is-invalid');
        field.classList.add('is-valid');
    }
}

/**
 * Initialize search features
 */
function initializeSearchFeatures() {
    const searchInputs = document.querySelectorAll('input[type="search"], input[name="search"]');
    
    searchInputs.forEach(input => {
        // Add search icon
        if (!input.parentElement.classList.contains('input-group')) {
            const wrapper = document.createElement('div');
            wrapper.className = 'input-group';
            input.parentNode.insertBefore(wrapper, input);
            wrapper.appendChild(input);
            
            const iconSpan = document.createElement('span');
            iconSpan.className = 'input-group-text';
            iconSpan.innerHTML = '<i class="fas fa-search"></i>';
            wrapper.appendChild(iconSpan);
        }
        
        // Add debounced search
        let searchTimeout;
        input.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(() => {
                if (input.value.length > 2 || input.value.length === 0) {
                    performSearch(input.value);
                }
            }, 300);
        });
    });
}

/**
 * Perform search operation
 */
function performSearch(query) {
    const currentPath = window.location.pathname;
    const url = new URL(window.location.href);
    
    if (query.trim()) {
        url.searchParams.set('search', query);
    } else {
        url.searchParams.delete('search');
    }
    
    // Update URL without page refresh for better UX
    window.history.pushState({}, '', url.toString());
    
    // Reload the page content (in a real SPA, this would be an AJAX call)
    if (query !== url.searchParams.get('search')) {
        window.location.reload();
    }
}

/**
 * Initialize tooltips
 */
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * Initialize modal dialogs
 */
function initializeModals() {
    // Auto-focus on modal inputs
    const modals = document.querySelectorAll('.modal');
    modals.forEach(modal => {
        modal.addEventListener('shown.bs.modal', function() {
            const autofocusElement = modal.querySelector('[autofocus]');
            if (autofocusElement) {
                autofocusElement.focus();
            }
        });
    });
}

/**
 * Refresh dashboard data
 */
function refreshDashboardData() {
    if (document.getElementById('dashboard-content')) {
        fetch('/api/dashboard-data/')
            .then(response => response.json())
            .then(data => {
                updateDashboardCards(data);
                updateCharts(data);
            })
            .catch(error => console.error('Error refreshing dashboard:', error));
    }
}

/**
 * Update dashboard metric cards
 */
function updateDashboardCards(data) {
    const updates = {
        'total-products': data.total_products,
        'today-sales': `KES ${data.today_sales.toLocaleString()}`,
        'low-stock-count': data.low_stock_count,
        'stock-value': `KES ${data.total_stock_value.toLocaleString()}`
    };
    
    Object.entries(updates).forEach(([id, value]) => {
        const element = document.getElementById(id);
        if (element) {
            element.textContent = value;
        }
    });
}

/**
 * Export data functionality
 */
function exportData() {
    const exportUrl = '/export-data/';
    const link = document.createElement('a');
    link.href = exportUrl;
    link.download = `abdi_smart_shop_export_${new Date().toISOString().split('T')[0]}.xlsx`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    showNotification('Export Started', 'Your data export is being prepared...', 'info');
}

/**
 * Print functionality
 */
function printReport() {
    window.print();
}

/**
 * Calculate profit margin
 */
function calculateProfitMargin(buyingPrice, sellingPrice) {
    if (sellingPrice <= 0) return 0;
    return ((sellingPrice - buyingPrice) / sellingPrice * 100).toFixed(2);
}

/**
 * Format currency for display
 */
function formatCurrency(amount, currency = 'KES') {
    return `${currency} ${parseFloat(amount).toLocaleString()}`;
}

/**
 * Confirmation dialog for delete actions
 */
function confirmDelete(message = 'Are you sure you want to delete this item?') {
    return confirm(message);
}

/**
 * Auto-save form data to localStorage
 */
function autoSaveForm(formId) {
    const form = document.getElementById(formId);
    if (!form) return;
    
    const saveKey = `abdi_smart_shop_${formId}`;
    
    // Save form data on input
    form.addEventListener('input', function() {
        const formData = new FormData(form);
        const data = {};
        for (let [key, value] of formData.entries()) {
            data[key] = value;
        }
        localStorage.setItem(saveKey, JSON.stringify(data));
    });
    
    // Load saved data on page load
    const savedData = localStorage.getItem(saveKey);
    if (savedData) {
        const data = JSON.parse(savedData);
        Object.entries(data).forEach(([key, value]) => {
            const field = form.querySelector(`[name="${key}"]`);
            if (field) {
                field.value = value;
            }
        });
    }
    
    // Clear saved data on successful submit
    form.addEventListener('submit', function() {
        localStorage.removeItem(saveKey);
    });
}

/**
 * Barcode scanner integration (if available)
 */
function initializeBarcodeScanner() {
    if ('BarcodeDetector' in window) {
        const barcodeDetector = new BarcodeDetector({
            formats: ['code_128', 'code_39', 'ean_13', 'ean_8']
        });
        
        // Add scanner button to barcode input fields
        const barcodeInputs = document.querySelectorAll('input[name*="barcode"]');
        barcodeInputs.forEach(input => {
            const scanButton = document.createElement('button');
            scanButton.type = 'button';
            scanButton.className = 'btn btn-outline-secondary';
            scanButton.innerHTML = '<i class="fas fa-camera"></i>';
            scanButton.title = 'Scan Barcode';
            
            input.parentElement.appendChild(scanButton);
            
            scanButton.addEventListener('click', () => {
                scanBarcode(input, barcodeDetector);
            });
        });
    }
}

/**
 * Scan barcode using device camera
 */
function scanBarcode(input, detector) {
    navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } })
        .then(stream => {
            const video = document.createElement('video');
            video.srcObject = stream;
            video.play();
            
            video.addEventListener('loadedmetadata', () => {
                detector.detect(video)
                    .then(barcodes => {
                        if (barcodes.length > 0) {
                            input.value = barcodes[0].rawValue;
                            input.dispatchEvent(new Event('input', { bubbles: true }));
                        }
                        stream.getTracks().forEach(track => track.stop());
                    })
                    .catch(error => {
                        console.error('Barcode detection error:', error);
                        stream.getTracks().forEach(track => track.stop());
                    });
            });
        })
        .catch(error => {
            console.error('Camera access error:', error);
            showNotification('Camera Error', 'Could not access camera for barcode scanning', 'warning');
        });
}

// Initialize barcode scanner if supported
document.addEventListener('DOMContentLoaded', initializeBarcodeScanner);

// Global utility functions
window.AbdiSmartShop = {
    showNotification,
    exportData,
    printReport,
    calculateProfitMargin,
    formatCurrency,
    confirmDelete,
    autoSaveForm
};