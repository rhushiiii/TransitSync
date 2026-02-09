import { useState, useEffect } from 'react';
import NetworkGraph from '../components/NetworkGraph';
import { useWebSocket } from '../hooks/useWebSocket';
import { RefreshCw, Filter, Layers } from 'lucide-react';
import api from '../services/api';
import './NetworkMap.css';

function NetworkMap() {
    const [routes, setRoutes] = useState([]);
    const [selectedMode, setSelectedMode] = useState('all');
    const [highlightedRoute, setHighlightedRoute] = useState(null);
    const { lastMessage, isConnected } = useWebSocket();

    useEffect(() => {
        loadRoutes();
    }, []);

    const loadRoutes = async () => {
        try {
            const data = await api.getRoutes();
            setRoutes(data);
        } catch (error) {
            console.error('Failed to load routes:', error);
        }
    };

    const filteredRoutes = selectedMode === 'all'
        ? routes
        : routes.filter(r => r.mode === selectedMode);

    return (
        <div className="network-map-page">
            <div className="map-controls">
                <div className="control-group">
                    <Filter size={18} />
                    <select
                        className="select"
                        value={selectedMode}
                        onChange={(e) => setSelectedMode(e.target.value)}
                    >
                        <option value="all">All Modes</option>
                        <option value="metro">Metro Only</option>
                        <option value="bus">Bus Only</option>
                        <option value="lastmile">Last Mile Only</option>
                    </select>
                </div>

                <div className="route-filter">
                    <Layers size={18} />
                    <span>Highlight Route:</span>
                    <select
                        className="select"
                        value={highlightedRoute || ''}
                        onChange={(e) => setHighlightedRoute(e.target.value || null)}
                    >
                        <option value="">None</option>
                        {filteredRoutes.map(route => (
                            <option key={route.id} value={route.id}>
                                {route.name}
                            </option>
                        ))}
                    </select>
                </div>

                <button className="btn btn-secondary" onClick={loadRoutes}>
                    <RefreshCw size={16} />
                    Refresh
                </button>
            </div>

            <div className="map-wrapper">
                <NetworkGraph
                    highlightedRoute={highlightedRoute}
                    selectedMode={selectedMode}
                />
            </div>

            <div className="map-stats">
                <div className="stat-item">
                    <span className="stat-value">{routes.filter(r => r.mode === 'metro').length}</span>
                    <span className="stat-label">Metro Lines</span>
                </div>
                <div className="stat-item">
                    <span className="stat-value">{routes.filter(r => r.mode === 'bus').length}</span>
                    <span className="stat-label">Bus Routes</span>
                </div>
                <div className="stat-item">
                    <span className="stat-value">{routes.filter(r => r.mode === 'lastmile').length}</span>
                    <span className="stat-label">Last Mile</span>
                </div>
                <div className="stat-item">
                    <div className={`live-indicator ${isConnected ? 'connected' : ''}`}>
                        <span className="live-dot"></span>
                        <span>{isConnected ? 'Live Updates' : 'Offline'}</span>
                    </div>
                </div>
            </div>
        </div>
    );
}

export default NetworkMap;
