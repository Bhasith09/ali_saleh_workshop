// Smooth scroll for navigation links
document.querySelectorAll('nav a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();
        document.querySelector(this.getAttribute('href')).scrollIntoView({
            behavior: 'smooth'
        });
    });
});

// Handle booking form submission
document.addEventListener('DOMContentLoaded', function() {
    const bookingForm = document.querySelector('#booking form');
    
    if (bookingForm) {
        bookingForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = new FormData(this);
            const submitButton = this.querySelector('button[type="submit"]');
            const originalButtonText = submitButton.textContent;
            
            // Show loading state
            submitButton.disabled = true;
            submitButton.textContent = 'Processing...';
            
            try {
                const response = await fetch(bookingForm.action, {
                    method: 'POST',
                    body: formData
                });
                
                const data = await response.json();
                
                // Remove any existing messages
                document.querySelectorAll('.booking-message').forEach(msg => msg.remove());
                
                // Create and display message
                const messageDiv = document.createElement('div');
                messageDiv.className = `booking-message ${data.success ? 'success' : 'error'}`;
                messageDiv.textContent = data.message;
                bookingForm.parentNode.insertBefore(messageDiv, bookingForm);
                
                // Reset form if successful
                if (data.success) {
                    bookingForm.reset();
                }
                
                // Scroll to show message
                messageDiv.scrollIntoView({ behavior: 'smooth', block: 'center' });
                
                // Remove message after 5 seconds
                setTimeout(() => messageDiv.remove(), 5000);
                
            } catch (error) {
                console.error('Error:', error);
                alert('An error occurred. Please try again.');
            } finally {
                // Restore button state
                submitButton.disabled = false;
                submitButton.textContent = originalButtonText;
            }
        });
    }
});

function toggleMenu() {
  const navLinks = document.querySelector('.nav-links');
  navLinks.classList.toggle('active');

  // Lock body scroll when menu is open (works on Android too)
  document.body.style.overflow = navLinks.classList.contains('active') ? 'hidden' : 'auto';

  // Auto-close menu when clicking any link
  document.querySelectorAll('.nav-links a').forEach(link => {
    link.addEventListener('click', () => {
      navLinks.classList.remove('active');
      document.body.style.overflow = 'auto';
    });
  });
}

// iOS & Android fix: handle viewport height
document.addEventListener('DOMContentLoaded', () => {
  const setVh = () => {
    let vh = window.innerHeight * 0.01;
    document.documentElement.style.setProperty('--vh', `${vh}px`);
  };
  setVh();
  window.addEventListener('resize', setVh);
});
