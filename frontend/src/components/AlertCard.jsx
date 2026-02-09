import { AlertTriangle, AlertCircle, Info, X, Clock, MapPin } from 'lucide-react';
import { formatDistanceToNow } from 'date-fns';
import { ALERT_SEVERITIES } from '../utils/constants';
import './AlertCard.css';

function AlertCard({ alert, onResolve }) {
    const severity = ALERT_SEVERITIES[alert.severity] || ALERT_SEVERITIES.medium;

    const getIcon = () => {
        switch (alert.alert_type) {
            case 'delay': return AlertCircle;
            case 'disruption': return AlertTriangle;
            case 'missed_connection': return Clock;
            case 'reroute': return MapPin;
            default: return Info;
        }
    };

    const Icon = getIcon();

    return (
        <div
            className={`alert-card ${alert.severity}`}
            style={{ borderLeftColor: severity.color }}
        >
            <div className="alert-icon" style={{ background: severity.bg, color: severity.color }}>
                <Icon size={20} />
            </div>

            <div className="alert-content">
                <div className="alert-header">
                    <span className="alert-type">{alert.alert_type.replace('_', ' ')}</span>
                    <span className="alert-time">
                        {formatDistanceToNow(new Date(alert.created_at), { addSuffix: true })}
                    </span>
                </div>

                <h4 className="alert-title">{alert.title}</h4>
                <p className="alert-message">{alert.message}</p>

                {alert.affected_services && (
                    <div className="alert-affected">
                        <span className="affected-label">Affected:</span>
                        <span className="affected-value">{alert.affected_services}</span>
                    </div>
                )}

                {alert.affected_stations && (
                    <div className="alert-affected">
                        <span className="affected-label">Stations:</span>
                        <span className="affected-value">{alert.affected_stations}</span>
                    </div>
                )}
            </div>

            {onResolve && (
                <button className="alert-resolve" onClick={() => onResolve(alert.id)} title="Resolve">
                    <X size={18} />
                </button>
            )}
        </div>
    );
}

export default AlertCard;
