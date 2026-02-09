import { useState, useEffect } from 'react';
import { AlertTriangle, Bell, CheckCircle, RefreshCw } from 'lucide-react';
import AlertCard from '../components/AlertCard';
import { useWebSocket } from '../hooks/useWebSocket';
import api from '../services/api';
import './Alerts.css';

function Alerts() {
    const [alerts, setAlerts] = useState([]);
    const [loading, setLoading] = useState(true);
    const [filter, setFilter] = useState('all');
    const { lastMessage } = useWebSocket();

    useEffect(() => {
        loadAlerts();
    }, []);

    // Handle real-time updates
    useEffect(() => {
        if (lastMessage) {
            if (lastMessage.type === 'alert') {
                setAlerts(prev => [lastMessage.alert, ...prev]);
            } else if (lastMessage.type === 'alert_resolved') {
                setAlerts(prev => prev.filter(a => a.id !== lastMessage.alert_id));
            } else if (lastMessage.type === 'delay_update') {
                // Could add to alerts or update existing
                loadAlerts();
            }
        }
    }, [lastMessage]);

    const loadAlerts = async () => {
        try {
            const data = await api.getAlerts();
            setAlerts(data);
        } catch (error) {
            console.error('Failed to load alerts:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleResolve = async (alertId) => {
        try {
            await api.resolveAlert(alertId);
            setAlerts(prev => prev.filter(a => a.id !== alertId));
        } catch (error) {
            console.error('Failed to resolve alert:', error);
        }
    };

    const filteredAlerts = filter === 'all'
        ? alerts
        : alerts.filter(a => a.alert_type === filter);

    const alertCounts = {
        all: alerts.length,
        delay: alerts.filter(a => a.alert_type === 'delay').length,
        disruption: alerts.filter(a => a.alert_type === 'disruption').length,
        missed_connection: alerts.filter(a => a.alert_type === 'missed_connection').length,
        reroute: alerts.filter(a => a.alert_type === 'reroute').length
    };

    return (
        <div className="alerts-page">
            <div className="alerts-header">
                <div className="alert-stats">
                    <div className="stat-card critical">
                        <AlertTriangle size={24} />
                        <div className="stat-info">
                            <span className="stat-value">{alertCounts.disruption}</span>
                            <span className="stat-label">Disruptions</span>
                        </div>
                    </div>
                    <div className="stat-card warning">
                        <Bell size={24} />
                        <div className="stat-info">
                            <span className="stat-value">{alertCounts.delay}</span>
                            <span className="stat-label">Delays</span>
                        </div>
                    </div>
                    <div className="stat-card info">
                        <CheckCircle size={24} />
                        <div className="stat-info">
                            <span className="stat-value">{alertCounts.all}</span>
                            <span className="stat-label">Total Active</span>
                        </div>
                    </div>
                </div>

                <div className="alerts-actions">
                    <div className="filter-tabs">
                        {['all', 'delay', 'disruption', 'missed_connection', 'reroute'].map(type => (
                            <button
                                key={type}
                                className={`filter-tab ${filter === type ? 'active' : ''}`}
                                onClick={() => setFilter(type)}
                            >
                                {type.replace('_', ' ')}
                                {alertCounts[type] > 0 && (
                                    <span className="tab-count">{alertCounts[type]}</span>
                                )}
                            </button>
                        ))}
                    </div>

                    <button className="btn btn-secondary" onClick={loadAlerts}>
                        <RefreshCw size={16} />
                        Refresh
                    </button>
                </div>
            </div>

            <div className="alerts-list">
                {loading ? (
                    <div className="loading-state">
                        <RefreshCw size={32} className="animate-spin" />
                        <p>Loading alerts...</p>
                    </div>
                ) : filteredAlerts.length === 0 ? (
                    <div className="empty-state">
                        <CheckCircle size={48} />
                        <h4>All Clear!</h4>
                        <p>No active alerts at this time. The transit system is running smoothly.</p>
                    </div>
                ) : (
                    filteredAlerts.map(alert => (
                        <AlertCard
                            key={alert.id}
                            alert={alert}
                            onResolve={handleResolve}
                        />
                    ))
                )}
            </div>
        </div>
    );
}

export default Alerts;
