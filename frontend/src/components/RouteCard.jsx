import { Train, Bus, Car, Clock, Users, AlertTriangle, ArrowRight } from 'lucide-react';
import { format } from 'date-fns';
import { TRANSPORT_MODES } from '../utils/constants';
import './RouteCard.css';

function RouteCard({ segment, index, isLast }) {
    const mode = TRANSPORT_MODES[segment.mode] || TRANSPORT_MODES.bus;

    const ModeIcon = segment.mode === 'metro' ? Train : segment.mode === 'bus' ? Bus : Car;

    const getDelayClass = (delay) => {
        if (delay === 0) return 'on-time';
        if (delay <= 5) return 'minor-delay';
        if (delay <= 10) return 'moderate-delay';
        return 'severe-delay';
    };

    const getCapacityLabel = (capacity) => {
        if (capacity < 0.5) return 'Low';
        if (capacity < 0.75) return 'Medium';
        return 'High';
    };

    return (
        <div className={`route-card ${segment.mode}`}>
            <div className="route-card-header">
                <div className="mode-indicator" style={{ background: mode.color }}>
                    <ModeIcon size={18} />
                </div>
                <div className="route-info">
                    <span className="route-name">{segment.route_name}</span>
                    <span className="route-mode">{mode.label}</span>
                </div>
                {segment.delay_minutes > 0 && (
                    <div className={`delay-badge ${getDelayClass(segment.delay_minutes)}`}>
                        <AlertTriangle size={14} />
                        <span>+{segment.delay_minutes} min</span>
                    </div>
                )}
            </div>

            <div className="route-card-body">
                <div className="station-row">
                    <div className="station-time">
                        <Clock size={14} />
                        <span>{format(new Date(segment.departure), 'HH:mm')}</span>
                    </div>
                    <div className="station-name">{segment.from_station}</div>
                </div>

                <div className="route-line" style={{ borderColor: mode.color }}>
                    <div className="route-duration">
                        {Math.round((new Date(segment.arrival) - new Date(segment.departure)) / 60000)} min
                    </div>
                </div>

                <div className="station-row">
                    <div className="station-time">
                        <Clock size={14} />
                        <span>{format(new Date(segment.arrival), 'HH:mm')}</span>
                    </div>
                    <div className="station-name">{segment.to_station}</div>
                </div>
            </div>

            <div className="route-card-footer">
                <div className="capacity-indicator">
                    <Users size={14} />
                    <span>Crowd: {getCapacityLabel(segment.capacity)}</span>
                    <div className="capacity-bar">
                        <div
                            className="capacity-fill"
                            style={{
                                width: `${segment.capacity * 100}%`,
                                background: segment.capacity > 0.75 ? 'var(--danger)' : segment.capacity > 0.5 ? 'var(--warning)' : 'var(--success)'
                            }}
                        />
                    </div>
                </div>
            </div>

            {!isLast && (
                <div className="transfer-indicator">
                    <ArrowRight size={16} />
                    <span>Transfer</span>
                </div>
            )}
        </div>
    );
}

export default RouteCard;
