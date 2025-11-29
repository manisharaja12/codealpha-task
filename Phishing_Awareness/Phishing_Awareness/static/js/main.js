// Main JavaScript functionality
document.addEventListener('DOMContentLoaded', function() {
    // Smooth scrolling for anchor links
    const links = document.querySelectorAll('a[href^="#"]');
    links.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });

    // Interactive elements on examples page
    const clickableElements = document.querySelectorAll('.clickable-element');
    const infoDisplay = document.getElementById('info-display');
    
    if (clickableElements.length > 0 && infoDisplay) {
        clickableElements.forEach(element => {
            element.addEventListener('click', function() {
                // Remove previous selections
                clickableElements.forEach(el => el.classList.remove('selected'));
                
                // Add selection to current element
                this.classList.add('selected');
                
                const info = this.getAttribute('data-info');
                infoDisplay.innerHTML = `<div class="info-popup">💡 ${info}</div>`;
                infoDisplay.style.display = 'block';
                
                // Auto-hide after 5 seconds
                setTimeout(() => {
                    infoDisplay.style.display = 'none';
                    this.classList.remove('selected');
                }, 5000);
            });
        });
    }

    // Add hover effects to cards
    const cards = document.querySelectorAll('.feature-card, .tactic-card, .example-card');
    cards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-5px)';
            this.style.transition = 'transform 0.3s ease';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });

    // Progress indicator for training modules
    const moduleSection = document.querySelectorAll('.module-section');
    if (moduleSection.length > 0) {
        let completedModules = 0;
        
        moduleSection.forEach((section, index) => {
            section.addEventListener('click', function() {
                if (!this.classList.contains('completed')) {
                    this.classList.add('completed');
                    this.style.borderLeft = '4px solid #28a745';
                    completedModules++;
                    
                    if (completedModules === moduleSection.length) {
                        showCompletionMessage();
                    }
                }
            });
        });
    }

    function showCompletionMessage() {
        const message = document.createElement('div');
        message.className = 'completion-message';
        message.innerHTML = `
            <div style="background: #d4edda; border: 1px solid #c3e6cb; color: #155724; padding: 1rem; border-radius: 5px; margin: 1rem 0; text-align: center;">
                🎉 Congratulations! You've completed all training modules. Ready for the quiz?
                <br><br>
                <a href="/quiz" class="btn btn-success">Take Quiz Now</a>
            </div>
        `;
        
        const container = document.querySelector('.training-container');
        if (container) {
            container.appendChild(message);
        }
    }
});