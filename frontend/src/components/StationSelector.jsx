import { useState, useEffect } from 'react';
import { MapPin, Search } from 'lucide-react';
import api from '../services/api';
import './StationSelector.css';

function StationSelector({ label, value, onChange, excludeStation }) {
    const [stations, setStations] = useState([]);
    const [search, setSearch] = useState('');
    const [isOpen, setIsOpen] = useState(false);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        loadStations();
    }, []);

    const loadStations = async () => {
        try {
            const data = await api.getStations();
            setStations(data);
        } catch (error) {
            console.error('Failed to load stations:', error);
        } finally {
            setLoading(false);
        }
    };

    const filteredStations = stations.filter(station =>
        station.name.toLowerCase().includes(search.toLowerCase()) &&
        station.name !== excludeStation
    );

    const handleSelect = (station) => {
        onChange(station.name);
        setSearch('');
        setIsOpen(false);
    };

    const getStationTypeColor = (type) => {
        switch (type) {
            case 'metro': return 'var(--metro-blue)';
            case 'bus': return 'var(--bus-green)';
            case 'lastmile': return 'var(--lastmile-pink)';
            default: return 'var(--primary)';
        }
    };

    return (
        <div className="station-selector">
            <label className="input-label">{label}</label>
            <div className="selector-container">
                <div
                    className={`selector-input ${isOpen ? 'focused' : ''}`}
                    onClick={() => setIsOpen(true)}
                >
                    <MapPin size={18} style={{ color: value ? 'var(--primary)' : 'var(--text-muted)' }} />
                    <input
                        type="text"
                        placeholder="Search station..."
                        value={isOpen ? search : value || ''}
                        onChange={(e) => setSearch(e.target.value)}
                        onFocus={() => setIsOpen(true)}
                        onBlur={() => setTimeout(() => setIsOpen(false), 200)}
                    />
                    <Search size={16} className="search-icon" />
                </div>

                {isOpen && (
                    <div className="station-dropdown">
                        {loading ? (
                            <div className="dropdown-loading">Loading stations...</div>
                        ) : filteredStations.length === 0 ? (
                            <div className="dropdown-empty">No stations found</div>
                        ) : (
                            filteredStations.map(station => (
                                <div
                                    key={station.id}
                                    className={`station-option ${value === station.name ? 'selected' : ''}`}
                                    onClick={() => handleSelect(station)}
                                >
                                    <div
                                        className="station-type-dot"
                                        style={{ background: getStationTypeColor(station.type) }}
                                    />
                                    <div className="station-info">
                                        <span className="station-name">{station.name}</span>
                                        <span className="station-type">{station.type}</span>
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                )}
            </div>
        </div>
    );
}

export default StationSelector;
