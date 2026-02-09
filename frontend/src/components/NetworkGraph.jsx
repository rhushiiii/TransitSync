import { useEffect, useState } from 'react';
import { MapContainer, TileLayer, Marker, Popup, Polyline, CircleMarker } from 'react-leaflet';
import { Icon, divIcon } from 'leaflet';
import api from '../services/api';
import { DEFAULT_MAP_CENTER, DEFAULT_MAP_ZOOM, ROUTE_COLORS } from '../utils/constants';
import './NetworkGraph.css';

function NetworkGraph({ highlightedRoute = null, selectedMode = 'all' }) {
    const [network, setNetwork] = useState({ nodes: [], edges: [] });
    const [routes, setRoutes] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        loadData();
    }, []);

    const loadData = async () => {
        try {
            const [networkData, routesData] = await Promise.all([
                api.getNetwork(),
                api.getRoutes()
            ]);
            setNetwork(networkData);
            setRoutes(routesData);
        } catch (error) {
            console.error('Failed to load network:', error);
        } finally {
            setLoading(false);
        }
    };

    const getFilteredRoutes = () => {
        if (selectedMode === 'all') return routes;
        return routes.filter(r => r.mode === selectedMode);
    };

    const getFilteredNodes = () => {
        if (selectedMode === 'all') return network.nodes;
        return network.nodes.filter(n => n.station_type === selectedMode || n.station_type === 'multi');
    };

    // ... helper functions (getNodeColor, getDelayColor, createStationIcon) ...

    const getNodeColor = (node) => {
        switch (node.station_type) {
            case 'metro': return '#3B82F6';
            case 'bus': return '#22C55E';
            case 'lastmile': return '#EC4899';
            default: return '#8B5CF6';
        }
    };

    const getDelayColor = (delay) => {
        if (delay === 0) return '#22C55E';
        if (delay <= 5) return '#F59E0B';
        if (delay <= 10) return '#EF4444';
        return '#DC2626';
    };

    const createStationIcon = (node) => {
        const isMulti = node.station_type === 'multi';
        const size = isMulti ? 16 : 12;

        return divIcon({
            className: 'custom-station-marker',
            html: `<div style="
        width: ${size}px;
        height: ${size}px;
        background: ${getNodeColor(node)};
        border: 2px solid white;
        border-radius: 50%;
        box-shadow: 0 2px 8px rgba(0,0,0,0.3);
      "></div>`,
            iconSize: [size, size],
            iconAnchor: [size / 2, size / 2]
        });
    };

    const getRoutePolylines = () => {
        const polylines = [];
        const displayRoutes = getFilteredRoutes();

        displayRoutes.forEach(route => {
            const coordinates = [];

            route.stations.forEach(stationName => {
                const node = network.nodes.find(n => n.name === stationName);
                if (node) {
                    coordinates.push([node.latitude, node.longitude]);
                }
            });

            if (coordinates.length > 1) {
                // Find max delay for this route
                const routeEdges = network.edges.filter(e => e.route_id === route.id);
                const maxDelay = Math.max(0, ...routeEdges.map(e => e.current_delay));

                const isHighlighted = highlightedRoute === route.id;
                const isAnyHighlighted = highlightedRoute !== null && highlightedRoute !== '';

                // Dim other routes if one is highlighted
                const opacity = isAnyHighlighted && !isHighlighted ? 0.2 : 0.8;
                const weight = isHighlighted ? 6 : 4;
                const color = ROUTE_COLORS[route.id] || route.color;

                polylines.push({
                    id: route.id,
                    positions: coordinates,
                    color: color,
                    weight: weight,
                    opacity: opacity,
                    delay: maxDelay,
                    zIndex: isHighlighted ? 1000 : 1 // Bring highlighted to front
                });
            }
        });

        return polylines;
    };

    if (loading) {
        return (
            <div className="map-loading">
                <div className="loading-spinner"></div>
                <p>Loading network map...</p>
            </div>
        );
    }

    return (
        <div className="network-graph">
            <MapContainer
                center={DEFAULT_MAP_CENTER}
                zoom={DEFAULT_MAP_ZOOM}
                style={{ height: '100%', width: '100%' }}
                zoomControl={true}
            >
                {/* ... TileLayer ... */}
                <TileLayer
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                    url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                />

                {/* Route Lines */}
                {getRoutePolylines().map(polyline => (
                    <Polyline
                        key={polyline.id}
                        positions={polyline.positions}
                        pathOptions={{
                            color: polyline.color,
                            weight: polyline.weight,
                            opacity: polyline.opacity,
                            zIndexOffset: polyline.zIndex
                        }}
                    >
                        <Popup>
                            <strong>{polyline.id}</strong>
                            {polyline.delay > 0 && (
                                <div style={{ color: getDelayColor(polyline.delay) }}>
                                    Delay: +{polyline.delay} min
                                </div>
                            )}
                        </Popup>
                    </Polyline>
                ))}

                {/* Station Markers */}
                {getFilteredNodes().map(node => (
                    <Marker
                        key={node.id}
                        position={[node.latitude, node.longitude]}
                        icon={createStationIcon(node)}
                    >
                        <Popup className="station-popup">
                            <div className="popup-content">
                                <strong>{node.name}</strong>
                                <span className="popup-type">{node.station_type}</span>
                            </div>
                        </Popup>
                    </Marker>
                ))}

                {/* Delay Indicators */}
                {network.edges.filter(e => e.current_delay > 5).map((edge, idx) => {
                    const fromNode = network.nodes.find(n => n.name === edge.from_station);
                    const toNode = network.nodes.find(n => n.name === edge.to_station);

                    if (!fromNode || !toNode) return null;

                    const midLat = (fromNode.latitude + toNode.latitude) / 2;
                    const midLon = (fromNode.longitude + toNode.longitude) / 2;

                    return (
                        <CircleMarker
                            key={`delay-${idx}`}
                            center={[midLat, midLon]}
                            radius={8}
                            color={getDelayColor(edge.current_delay)}
                            fillColor={getDelayColor(edge.current_delay)}
                            fillOpacity={0.8}
                        >
                            <Popup>
                                <strong>{edge.route_id}</strong><br />
                                {edge.from_station} → {edge.to_station}<br />
                                <span style={{ color: getDelayColor(edge.current_delay) }}>
                                    Delay: +{edge.current_delay} min
                                </span>
                            </Popup>
                        </CircleMarker>
                    );
                })}
            </MapContainer>

            <div className="map-legend">
                <div className="legend-title">Transit Lines</div>
                {getFilteredRoutes().slice(0, 6).map(route => (
                    <div key={route.id} className="legend-item">
                        <div
                            className="legend-color"
                            style={{ background: ROUTE_COLORS[route.id] || route.color }}
                        />
                        <span>{route.name}</span>
                    </div>
                ))}
            </div>
        </div>
    );
}

export default NetworkGraph;
