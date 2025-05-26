document.addEventListener('DOMContentLoaded', () => {
    console.log('MovieMatcher PWA loaded');

    if (window.matchMedia('(display-mode: standalone)').matches) {
        console.log('Running in standalone mode');
        document.body.classList.add('standalone');
    }

    updateNetworkStatus();
    window.addEventListener('online', updateNetworkStatus);
    window.addEventListener('offline', updateNetworkStatus);

    setupInstallListeners();
});

function updateNetworkStatus() {
    const isOnline = navigator.onLine;

    if (!isOnline) {
        showNotification('You are offline. Some features may not be available.');
    } else {
        if ('serviceWorker' in navigator && 'SyncManager' in window) {
            navigator.serviceWorker.ready.then(registration => {
                return registration.sync.register('background-sync');
            }).catch(error => {
                console.log('Background sync registration failed:', error);
            });
        }
    }
}

function showNotification(message) {
    let notification = document.querySelector('.app-notification');

    if (!notification) {
        notification = document.createElement('div');
        notification.className = 'app-notification';
        document.body.appendChild(notification);
    }

    notification.textContent = message;
    notification.classList.add('show');

    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => {
            if (document.body.contains(notification)) {
                document.body.removeChild(notification);
            }
        }, 300); // wait for fade-out animation
    }, 5000);
}

function setupInstallListeners() {
    let deferredPrompt;

    window.addEventListener('beforeinstallprompt', (e) => {
        console.log('Install prompt triggered');
        // e.preventDefault(); // Allow browser to show its own install prompt
        deferredPrompt = e;

        // Remove custom banner logic
        // const installBanner = document.getElementById('install-banner');
        // if (installBanner) {
        //     installBanner.style.display = 'block';
        // }
    });

    // Remove custom install button logic
    // const installButton = document.getElementById('install-button');
    // if (installButton) {
    //     installButton.addEventListener('click', async () => {
    //         if (deferredPrompt) {
    //             deferredPrompt.prompt();
    //             const { outcome } = await deferredPrompt.userChoice;
    //             console.log('Install prompt result:', outcome);
    //             deferredPrompt = null;
    //             document.getElementById('install-banner').style.display = 'none';
    //         }
    //     });
    // }

    // Remove custom dismiss button logic
    // const dismissButton = document.getElementById('dismiss-button');
    // if (dismissButton) {
    //     dismissButton.addEventListener('click', () => {
    //         document.getElementById('install-banner').style.display = 'none';
    //         deferredPrompt = null;
    //     });
    // }

    window.addEventListener('appinstalled', () => {
        console.log('PWA was installed');
        // Remove custom banner logic related to appinstalled event
        // const installBanner = document.getElementById('install-banner');
        // if (installBanner) {
        //     installBanner.style.display = 'none';
        // }
        showNotification('MovieMatcher has been installed successfully!');
    });
}

function addToFavorites(movieId) {
    fetch('/api/favorites/add', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ movie_id: movieId })
    })
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok');
            }
            return response.json();
        })
        .then(data => {
            showNotification('Movie added to favorites!');
        })
        .catch(error => {
            console.error('Error adding to favorites:', error);

            if (!navigator.onLine) {
                console.log('Storing favorite action for later sync');
                showNotification('You\'re offline. Movie will be added to favorites when you\'re back online.');

                if ('serviceWorker' in navigator && 'SyncManager' in window) {
                    navigator.serviceWorker.ready.then(registration => {
                        return registration.sync.register('background-sync');
                    });
                }
            }
        });
}

function searchMoviesOffline(query) {
    console.log('Performing offline search for:', query);
    return [];
} 