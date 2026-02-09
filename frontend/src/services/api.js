const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const api = {
    // Stations
    async getStations() {
        const res = await fetch(`${API_URL}/stations`);
        if (!res.ok) throw new Error('Failed to fetch stations');
        return res.json();
    },

    // Routes
    async getRoutes() {
        const res = await fetch(`${API_URL}/routes`);
        if (!res.ok) throw new Error('Failed to fetch routes');
        return res.json();
    },

    // Network
    async getNetwork() {
        const res = await fetch(`${API_URL}/network`);
        if (!res.ok) throw new Error('Failed to fetch network');
        return res.json();
    },

    // Plan Route
    async planRoute(origin, destination, departureTime) {
        const res = await fetch(`${API_URL}/plan-route`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                origin,
                destination,
                departure_time: departureTime
            })
        });
        if (!res.ok) {
            const error = await res.json();
            throw new Error(error.detail || 'Failed to plan route');
        }
        return res.json();
    },

    // Predict Miss
    async predictMiss(serviceId, connectingServiceId, transferStation) {
        const res = await fetch(`${API_URL}/predict-miss`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                service_id: serviceId,
                connecting_service_id: connectingServiceId,
                transfer_station: transferStation
            })
        });
        if (!res.ok) throw new Error('Failed to predict miss');
        return res.json();
    },

    // Alerts
    async getAlerts() {
        const res = await fetch(`${API_URL}/alerts`);
        if (!res.ok) throw new Error('Failed to fetch alerts');
        return res.json();
    },

    // Inject Delay
    async injectDelay(serviceId, delayMinutes, reason) {
        const res = await fetch(`${API_URL}/alerts/inject-delay`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                service_id: serviceId,
                delay_minutes: delayMinutes,
                reason
            })
        });
        if (!res.ok) throw new Error('Failed to inject delay');
        return res.json();
    },

    // Inject Disruption
    async injectDisruption(routeId, affectedStations, severity, message) {
        const res = await fetch(`${API_URL}/alerts/inject-disruption`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                route_id: routeId,
                affected_stations: affectedStations,
                severity,
                message
            })
        });
        if (!res.ok) throw new Error('Failed to inject disruption');
        return res.json();
    },

    // Simulate Random Delay
    async simulateRandomDelay() {
        const res = await fetch(`${API_URL}/simulate/delay`, { method: 'POST' });
        if (!res.ok) throw new Error('Failed to simulate delay');
        return res.json();
    },

    // Simulate Disruption
    async simulateDisruption(routeId) {
        const res = await fetch(`${API_URL}/simulate/disruption/${routeId}`, { method: 'POST' });
        if (!res.ok) throw new Error('Failed to simulate disruption');
        return res.json();
    },

    // Resolve Alert
    async resolveAlert(alertId) {
        const res = await fetch(`${API_URL}/alerts/${alertId}`, { method: 'DELETE' });
        if (!res.ok) throw new Error('Failed to resolve alert');
        return res.json();
    }
};

export default api;
