import { useState } from 'react';
import { Navigation, Clock, AlertTriangle, ArrowRight, RefreshCw } from 'lucide-react';
import { format } from 'date-fns';
import StationSelector from '../components/StationSelector';
import RouteCard from '../components/RouteCard';
import { useWebSocket } from '../hooks/useWebSocket';
import api from '../services/api';
import './RoutePlanner.css';

function RoutePlanner() {
    const [origin, setOrigin] = useState('');
    const [destination, setDestination] = useState('');
    const [departureTime, setDepartureTime] = useState(
        format(new Date(), "yyyy-MM-dd'T'HH:mm")
    );
    const [route, setRoute] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const { lastMessage } = useWebSocket();

    const handlePlanRoute = async () => {
        if (!origin || !destination) {
            setError('Please select both origin and destination');
            return;
        }

        if (origin === destination) {
            setError('Origin and destination must be different');
            return;
        }

        setLoading(true);
        setError(null);
        setRoute(null);

        try {
            const data = await api.planRoute(origin, destination, new Date(departureTime).toISOString());
            setRoute(data);
        } catch (err) {
            setError(err.message || 'Failed to plan route');
        } finally {
            setLoading(false);
        }
    };

    const handleSwapStations = () => {
        const temp = origin;
        setOrigin(destination);
        setDestination(temp);
    };

    return (
        <div className="route-planner">
            <div className="planner-grid">
                <div className="planner-form card">
                    <div className="form-header">
                        <Navigation size={22} />
                        <h3>Plan Your Journey</h3>
                    </div>

                    <div className="stations-input">
                        <StationSelector
                            label="From"
                            value={origin}
                            onChange={setOrigin}
                            excludeStation={destination}
                        />

                        <button
                            className="swap-btn"
                            onClick={handleSwapStations}
                            title="Swap stations"
                        >
                            <RefreshCw size={16} />
                        </button>

                        <StationSelector
                            label="To"
                            value={destination}
                            onChange={setDestination}
                            excludeStation={origin}
                        />
                    </div>

                    <div className="input-group">
                        <label className="input-label">Departure Time</label>
                        <input
                            type="datetime-local"
                            className="input"
                            value={departureTime}
                            onChange={(e) => setDepartureTime(e.target.value)}
                        />
                    </div>

                    <button
                        className="btn btn-primary full-width"
                        onClick={handlePlanRoute}
                        disabled={loading || !origin || !destination}
                    >
                        {loading ? (
                            <>
                                <RefreshCw size={18} className="animate-spin" />
                                Planning...
                            </>
                        ) : (
                            <>
                                <Navigation size={18} />
                                Find Route
                            </>
                        )}
                    </button>

                    {error && (
                        <div className="error-message">
                            <AlertTriangle size={16} />
                            {error}
                        </div>
                    )}
                </div>

                <div className="planner-results">
                    {route ? (
                        <>
                            <div className="route-summary card">
                                <div className="summary-header">
                                    <h3>Recommended Route</h3>
                                    <div className="summary-stats">
                                        <div className="stat">
                                            <Clock size={16} />
                                            <span>{route.total_duration_minutes} min</span>
                                        </div>
                                        <div className="stat">
                                            <ArrowRight size={16} />
                                            <span>{route.transfer_count} transfers</span>
                                        </div>
                                    </div>
                                </div>

                                <div className="route-times">
                                    <div className="time-block">
                                        <span className="time-label">Depart</span>
                                        <span className="time-value">{format(new Date(route.departure_time), 'HH:mm')}</span>
                                        <span className="time-station">{route.origin}</span>
                                    </div>
                                    <div className="time-arrow">
                                        <ArrowRight size={20} />
                                    </div>
                                    <div className="time-block">
                                        <span className="time-label">Arrive</span>
                                        <span className="time-value">{format(new Date(route.arrival_time), 'HH:mm')}</span>
                                        <span className="time-station">{route.destination}</span>
                                    </div>
                                </div>

                                {route.warnings.length > 0 && (
                                    <div className="route-warnings">
                                        {route.warnings.map((warning, idx) => (
                                            <div key={idx} className="warning-item">
                                                <AlertTriangle size={14} />
                                                <span>{warning}</span>
                                            </div>
                                        ))}
                                    </div>
                                )}
                            </div>

                            <div className="route-segments">
                                {route.segments.map((segment, idx) => (
                                    <RouteCard
                                        key={idx}
                                        segment={segment}
                                        index={idx}
                                        isLast={idx === route.segments.length - 1}
                                    />
                                ))}
                            </div>
                        </>
                    ) : (
                        <div className="empty-state card">
                            <Navigation size={48} />
                            <h4>Plan Your Multimodal Journey</h4>
                            <p>Select origin and destination to find the optimal route across metro, bus, and last-mile services.</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}

export default RoutePlanner;
