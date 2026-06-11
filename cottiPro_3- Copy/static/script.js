// Custom JavaScript for the application
// Note: Page-specific scripts are defined inline in each template

// Search Bar Animation
document.addEventListener('DOMContentLoaded', function () {
    const searchWrapper = document.getElementById('searchWrapper');
    const searchBtn = document.getElementById('searchBtn');
    const searchInput = document.querySelector('.search-bar-input');

    if (searchWrapper && searchBtn) {
        searchBtn.addEventListener('click', function () {
            searchWrapper.classList.toggle('expanded');
            if (searchWrapper.classList.contains('expanded') && searchInput) {
                searchInput.focus();
            }
        });

        // Close search on outside click
        document.addEventListener('click', function (e) {
            if (!searchWrapper.contains(e.target)) {
                searchWrapper.classList.remove('expanded');
            }
        });

        // Close search on Escape key
        document.addEventListener('keydown', function (e) {
            if (e.key === 'Escape') {
                searchWrapper.classList.remove('expanded');
            }
        });
    }

    // Navbar scroll effect
    const navbar = document.getElementById('mainNavbar');
    if (navbar) {
        let lastScroll = 0;
        window.addEventListener('scroll', function () {
            const currentScroll = window.pageYOffset;

            if (currentScroll > 50) {
                navbar.classList.add('shrunk');
            } else {
                navbar.classList.remove('shrunk');
            }

            lastScroll = currentScroll;
        });
    }

    // Notification bell click handler
    const notificationBell = document.querySelector('.notification-bell');
    if (notificationBell) {
        notificationBell.addEventListener('click', function () {
            // Add your notification handling logic here
            console.log('Notifications clicked');
        });
    }
});
