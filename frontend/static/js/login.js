/**
 * Login Page JavaScript
 * Handles OTP request, verification, and user authentication
 */

let currentTab = 'email';
let otpTimers = {
    email: null,
    phone: null
};
let otpExpiryTime = {
    email: null,
    phone: null
};

// Switch between email and phone tabs
function switchTab(tab) {
    currentTab = tab;
    
    // Update tab buttons
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.remove('active');
    });
    event.target.classList.add('active');
    
    // Update tab content
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    document.getElementById(`${tab}-tab`).classList.add('active');
    
    // Clear message
    hideMessage();
}

// Show message
function showMessage(text, type = 'info') {
    const messageEl = document.getElementById('message');
    messageEl.textContent = text;
    messageEl.className = `message ${type}`;
    messageEl.style.display = 'block';
}

// Hide message
function hideMessage() {
    const messageEl = document.getElementById('message');
    messageEl.style.display = 'none';
}

// Request OTP
async function requestOTP(event, type) {
    event.preventDefault();
    
    const form = event.target;
    const button = document.getElementById(`${type}-request-btn`);
    const originalText = button.innerHTML;
    
    // Get form data
    const formData = new FormData(form);
    const data = {
        [type]: formData.get(type),
        name: formData.get('name')
    };
    
    try {
        // Show loading
        button.disabled = true;
        button.innerHTML = 'Sending OTP<span class="loading"></span>';
        hideMessage();
        
        // Send request
        const response = await fetch('/api/auth/request-otp', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (response.ok && result.success) {
            // Show OTP section
            document.getElementById(`${type}-request-section`).style.display = 'none';
            document.getElementById(`${type}-otp-section`).classList.add('active');
            
            // Display contact info
            document.getElementById(`${type}-display`).textContent = result.contact;
            
            // Start timer
            startOTPTimer(type, result.expires_in || 600);
            
            // Focus first OTP input
            const firstInput = document.querySelector(`#${type}-otp-section .otp-input`);
            if (firstInput) firstInput.focus();
            
            showMessage(`OTP sent successfully to your ${type}!`, 'success');
        } else {
            showMessage(result.error || 'Failed to send OTP. Please try again.', 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showMessage('Network error. Please check your connection and try again.', 'error');
    } finally {
        button.disabled = false;
        button.innerHTML = originalText;
    }
}

// Verify OTP
async function verifyOTP(event, type) {
    event.preventDefault();
    
    const button = document.getElementById(`${type}-verify-btn`);
    const originalText = button.innerHTML;
    
    // Get OTP from inputs
    const otpInputs = document.querySelectorAll(`#${type}-otp-section .otp-input`);
    const otp = Array.from(otpInputs).map(input => input.value).join('');
    
    if (otp.length !== 6) {
        showMessage('Please enter all 6 digits of the OTP', 'error');
        return;
    }
    
    // Get contact info
    const contact = document.getElementById(`${type}-display`).textContent;
    
    const data = {
        [type]: contact,
        otp: otp
    };
    
    try {
        // Show loading
        button.disabled = true;
        button.innerHTML = 'Verifying<span class="loading"></span>';
        hideMessage();
        
        // Send request
        const response = await fetch('/api/auth/verify-otp', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (response.ok && result.success) {
            // Store session token
            localStorage.setItem('session_token', result.session_token);
            localStorage.setItem('user', JSON.stringify(result.user));
            
            showMessage('Login successful! Redirecting...', 'success');
            
            // Redirect to home or dashboard
            setTimeout(() => {
                window.location.href = '/';
            }, 1500);
        } else {
            showMessage(result.error || 'Invalid OTP. Please try again.', 'error');
            
            // Clear OTP inputs
            otpInputs.forEach(input => input.value = '');
            otpInputs[0].focus();
        }
    } catch (error) {
        console.error('Error:', error);
        showMessage('Network error. Please check your connection and try again.', 'error');
    } finally {
        button.disabled = false;
        button.innerHTML = originalText;
    }
}

// Resend OTP
async function resendOTP(type) {
    const contact = document.getElementById(`${type}-display`).textContent;
    const button = document.getElementById(`${type}-resend-btn`);
    const originalText = button.innerHTML;
    
    const data = {
        [type]: contact
    };
    
    try {
        button.disabled = true;
        button.innerHTML = 'Sending<span class="loading"></span>';
        hideMessage();
        
        const response = await fetch('/api/auth/resend-otp', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (response.ok && result.success) {
            showMessage('OTP resent successfully!', 'success');
            
            // Restart timer
            startOTPTimer(type, result.expires_in || 600);
            
            // Clear OTP inputs
            const otpInputs = document.querySelectorAll(`#${type}-otp-section .otp-input`);
            otpInputs.forEach(input => input.value = '');
            otpInputs[0].focus();
        } else {
            showMessage(result.error || 'Failed to resend OTP. Please try again.', 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showMessage('Network error. Please try again.', 'error');
    } finally {
        button.disabled = false;
        button.innerHTML = originalText;
    }
}

// Back to request form
function backToRequest(type) {
    document.getElementById(`${type}-otp-section`).classList.remove('active');
    document.getElementById(`${type}-request-section`).style.display = 'block';
    
    // Clear timer
    if (otpTimers[type]) {
        clearInterval(otpTimers[type]);
        otpTimers[type] = null;
    }
    
    // Clear OTP inputs
    const otpInputs = document.querySelectorAll(`#${type}-otp-section .otp-input`);
    otpInputs.forEach(input => input.value = '');
    
    hideMessage();
}

// Start OTP timer
function startOTPTimer(type, seconds) {
    // Clear existing timer
    if (otpTimers[type]) {
        clearInterval(otpTimers[type]);
    }
    
    const timerEl = document.getElementById(`${type}-timer`);
    otpExpiryTime[type] = Date.now() + (seconds * 1000);
    
    function updateTimer() {
        const remaining = Math.max(0, Math.floor((otpExpiryTime[type] - Date.now()) / 1000));
        
        if (remaining <= 0) {
            timerEl.textContent = 'OTP expired. Please request a new one.';
            timerEl.classList.add('warning');
            clearInterval(otpTimers[type]);
            otpTimers[type] = null;
            return;
        }
        
        const minutes = Math.floor(remaining / 60);
        const secs = remaining % 60;
        timerEl.textContent = `OTP expires in ${minutes}:${secs.toString().padStart(2, '0')}`;
        
        if (remaining <= 60) {
            timerEl.classList.add('warning');
        } else {
            timerEl.classList.remove('warning');
        }
    }
    
    updateTimer();
    otpTimers[type] = setInterval(updateTimer, 1000);
}

// OTP input auto-focus
document.addEventListener('DOMContentLoaded', () => {
    const otpInputs = document.querySelectorAll('.otp-input');
    
    otpInputs.forEach((input, index) => {
        // Auto-focus next input
        input.addEventListener('input', (e) => {
            if (e.target.value.length === 1 && index < otpInputs.length - 1) {
                otpInputs[index + 1].focus();
            }
        });
        
        // Handle backspace
        input.addEventListener('keydown', (e) => {
            if (e.key === 'Backspace' && e.target.value === '' && index > 0) {
                otpInputs[index - 1].focus();
            }
        });
        
        // Only allow numbers
        input.addEventListener('keypress', (e) => {
            if (!/[0-9]/.test(e.key)) {
                e.preventDefault();
            }
        });
        
        // Handle paste
        input.addEventListener('paste', (e) => {
            e.preventDefault();
            const pastedData = e.clipboardData.getData('text').replace(/\D/g, '');
            
            if (pastedData.length === 6) {
                otpInputs.forEach((inp, idx) => {
                    inp.value = pastedData[idx] || '';
                });
                otpInputs[5].focus();
            }
        });
    });
});
