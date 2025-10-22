let map;
const locations = [];

function initMap() {
    // Request location access
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(position => {
            const userLocation = {
                lat: position.coords.latitude,
                lng: position.coords.longitude
            };

            // Create the map, centered at the user's location
            map = new google.maps.Map(document.getElementById('map'), {
                center: userLocation,
                zoom: 15,
                mapTypeId: 'satellite'
            });

            // Add a marker for the user's location
            addMarker(userLocation);
            locations.push(userLocation);

        }, () => {
            // Handle location access denial
            alert("Location access denied. Centering map on a default location.");
            map = new google.maps.Map(document.getElementById('map'), {
                center: { lat: 0, lng: 0 },
                zoom: 2,
                mapTypeId: 'satellite'
            });
        });
    } else {
        // Handle no geolocation support
        alert("Your browser doesn't support geolocation. Centering map on a default location.");
        map = new google.maps.Map(document.getElementById('map'), {
            center: { lat: 0, lng: 0 },
            zoom: 2,
            mapTypeId: 'satellite'
        });
    }
}

function addMarker(location) {
    new google.maps.Marker({
        position: location,
        map: map
    });
}

// Load the Google Maps API
const apiKey = 'YOUR_API_KEY';
const script = document.createElement('script');
script.src = `https://maps.googleapis.com/maps/api/js?key=${apiKey}&callback=initMap`;
script.async = true;
script.defer = true;
document.head.appendChild(script);