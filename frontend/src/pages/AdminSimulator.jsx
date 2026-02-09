import { useState, useEffect } from 'react';
import { Settings, Zap, Activity, MessageSquare } from 'lucide-react';
import DelayInjector from '../components/DelayInjector';
import AlertCard from '../components/AlertCard';
import { useWebSocket } from '../hooks/useWebSocket';
import api from '../services/api';
import './AdminSimulator.css';

function AdminSimulator() {
    const [alerts, setAlerts] = useState([]);
    const { messages, isConnected } = useWebSocket();

    useEffect(() => {
        loadAlerts();
    }, []);

    const loadAlerts = async () => {
        try {
            const data = await api.getAlerts();
            setAlerts(data.slice(0, 5));
        } catch (error) {
            console.error('Failed to load alerts:', error);
        }
    };

    const recentEvents = messages.slice(-10).reverse();

    return (
        <div className="admin-page">
            <div className="admin-grid">
                <div className="admin-section">
                    <div className="card">
                        <div className="card-header">
                            <h3 className="card-title">
                                <Settings size={20} />
                                Simulation Controls
                            </h3>
                        </div>
                        <DelayInjector onInjected={loadAlerts} />
                    </div>
                </div>

                <div className="admin-section">
                    <div className="card">
                        <div className="card-header">
                            <h3 className="card-title">
                                <Activity size={20} />
                                WebSocket Feed
                            </h3>
                            <div className={`ws-status ${isConnected ? 'connected' : 'disconnected'}`}>
                                <span className="status-dot"></span>
                                {isConnected ? 'Connected' : 'Disconnected'}
                            </div>
                        </div>

                        <div className="event-feed">
                            {recentEvents.length === 0 ? (
                                <div className="empty-feed">
                                    <MessageSquare size={32} />
                                    <p>No events yet. Inject a delay or disruption to see real-time updates.</p>
                                </div>
                            ) : (
                                recentEvents.map((event, idx) => (
                                    <div key={idx} className={`event-item ${event.type}`}>
                                        <div className="event-type">{event.type.replace('_', ' ')}</div>
                                        <div className="event-content">
                                            {event.type === 'delay_update' && (
                                                <span>
                                                    <strong>{event.route_id}</strong> delayed by {event.delay_minutes} min
                                                </span>
                                            )}
                                            {event.type === 'disruption' && (
                                                <span>
                                                    <strong>{event.route_id}</strong> disrupted - {event.message}
                                                </span>
                                            )}
                                            {event.type === 'alert' && (
                                                <span>
                                                    <strong>{event.alert?.title}</strong>
                                                </span>
                                            )}
                                            {event.type === 'data_update' && (
                                                <span>{event.message}</span>
                                            )}
                                            {event.type === 'pong' && (
                                                <span>Heartbeat: {event.message}</span>
                                            )}
                                        </div>
                                        <div className="event-time">
                                            {event.timestamp ? new Date(event.timestamp).toLocaleTimeString() : 'now'}
                                        </div>
                                    </div>
                                ))
                            )}
                        </div>
                    </div>
                </div>

                <div className="admin-section full-width">
                    <div className="card">
                        <div className="card-header">
                            <h3 className="card-title">
                                <Zap size={20} />
                                Recent Alerts
                            </h3>
                        </div>

                        <div className="alert-list">
                            {alerts.length === 0 ? (
                                <p className="no-alerts">No active alerts</p>
                            ) : (
                                alerts.map(alert => (
                                    <AlertCard key={alert.id} alert={alert} />
                                ))
                            )}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}

export default AdminSimulator;
