import { useState, useEffect } from 'react';
import api from '../services/api';
import { Zap, Clock, AlertTriangle, RefreshCw } from 'lucide-react';
import './DelayInjector.css';

function DelayInjector({ onInjected }) {
    const [routes, setRoutes] = useState([]);
    const [selectedRoute, setSelectedRoute] = useState('');
    const [delayAmount, setDelayAmount] = useState(10);
    const [reason, setReason] = useState('Signal failure');
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);

    const reasons = [
        'Signal failure',
        'Overcrowding at station',
        'Technical issue',
        'Weather conditions',
        'Track maintenance',
        'Medical emergency',
        'Security check'
    ];

    useEffect(() => {
        loadRoutes();
    }, []);

    const loadRoutes = async () => {
        try {
            const data = await api.getRoutes();
            setRoutes(data);
            if (data.length > 0) {
                setSelectedRoute(data[0].id);
            }
        } catch (error) {
            console.error('Failed to load routes:', error);
        }
    };

    const handleRandomDelay = async () => {
        setLoading(true);
        setResult(null);
        try {
            const data = await api.simulateRandomDelay();
            setResult({ type: 'success', message: data.message });
            if (onInjected) onInjected();
        } catch (error) {
            setResult({ type: 'error', message: 'Failed to simulate delay' });
        } finally {
            setLoading(false);
        }
    };

    const handleDisruption = async () => {
        if (!selectedRoute) return;

        setLoading(true);
        setResult(null);
        try {
            const data = await api.simulateDisruption(selectedRoute);
            setResult({ type: 'success', message: data.message });
            if (onInjected) onInjected();
        } catch (error) {
            setResult({ type: 'error', message: 'Failed to simulate disruption' });
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="delay-injector">
            <div className="injector-section">
                <h4 className="section-title">
                    <Clock size={18} />
                    Quick Actions
                </h4>

                <button
                    className="btn btn-primary full-width"
                    onClick={handleRandomDelay}
                    disabled={loading}
                >
                    <Zap size={18} />
                    {loading ? 'Simulating...' : 'Random Delay Event'}
                </button>
            </div>

            <div className="injector-section">
                <h4 className="section-title">
                    <AlertTriangle size={18} />
                    Route Disruption
                </h4>

                <div className="input-group">
                    <label className="input-label">Select Route</label>
                    <select
                        className="select"
                        value={selectedRoute}
                        onChange={(e) => setSelectedRoute(e.target.value)}
                    >
                        {routes.map(route => (
                            <option key={route.id} value={route.id}>
                                {route.name} ({route.mode})
                            </option>
                        ))}
                    </select>
                </div>

                <button
                    className="btn btn-danger full-width"
                    onClick={handleDisruption}
                    disabled={loading || !selectedRoute}
                >
                    <AlertTriangle size={18} />
                    {loading ? 'Creating...' : 'Trigger Disruption'}
                </button>
            </div>

            {result && (
                <div className={`injector-result ${result.type}`}>
                    {result.message}
                </div>
            )}

            <div className="injector-hint">
                <RefreshCw size={14} />
                <span>Events will broadcast via WebSocket to all connected clients</span>
            </div>
        </div>
    );
}

export default DelayInjector;
