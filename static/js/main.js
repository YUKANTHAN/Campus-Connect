// Campus Connect - Main JS

document.addEventListener('DOMContentLoaded', () => {
    // Auto-dismiss Flash Messages
    const alerts = document.querySelectorAll('.flash-alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
            alert.style.opacity = '0';
            alert.style.transform = 'translateX(100%)';
            setTimeout(() => alert.remove(), 400);
        }, 4000);
    });

    // Map Toggle Logic (Mock for Sprint 1)
    const toggles = document.querySelectorAll('.btn-toggle');
    toggles.forEach(toggle => {
        toggle.addEventListener('click', (e) => {
            e.currentTarget.classList.toggle('active');
            // Notification toast could go here
            console.log(`Toggled ${e.currentTarget.title}`);
        });
    });

    // Interactive Hover Effects on Cards
    const cards = document.querySelectorAll('.glass-card');
    cards.forEach(card => {
        card.addEventListener('mousemove', (e) => {
            const rect = card.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            
            // Subtle dynamic shine
            card.style.background = `rgba(30, 41, 59, 0.6) radial-gradient(circle at ${x}px ${y}px, rgba(139, 92, 246, 0.1), transparent 40%)`;
        });
        
        card.addEventListener('mouseleave', () => {
            card.style.background = 'var(--glass-bg)';
        });
    });
});
