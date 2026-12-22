// NAVBAR TOGGLE --------------------------------------------------
const hamburger = document.querySelector('.hamburger');
    const navMenu = document.querySelector('.nav-menu');

    hamburger.addEventListener('click', () => {
        navMenu.classList.toggle('active');
    });



// Filter functionality for Jobs in demand section
document.addEventListener('DOMContentLoaded', function() {
    const jobsSection = document.querySelector('.jobs-demand');
    if (!jobsSection) return;

    const filterBtns = jobsSection.querySelectorAll('.filter-btn');
    const jobCards = jobsSection.querySelectorAll('.job-card');
    const emptyMsg = jobsSection.querySelector('#no-jobs-filtered');

    filterBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            filterBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            const filterValue = btn.getAttribute('data-filter');
            let visibleCount = 0;

            jobCards.forEach(card => {
                if (filterValue === 'recent' || card.getAttribute('data-category') === filterValue) {
                    card.style.display = '';
                    visibleCount++;
                } else {
                    card.style.display = 'none';
                }
            });

            if (emptyMsg) {
                emptyMsg.style.display = visibleCount === 0 ? 'block' : 'none';
            }
        });
    });
});