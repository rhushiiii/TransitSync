export const TRANSPORT_MODES = {
    metro: { label: 'Metro', color: '#3B82F6', icon: 'train' },
    bus: { label: 'Bus', color: '#22C55E', icon: 'bus' },
    lastmile: { label: 'Auto/Cab', color: '#EC4899', icon: 'car' }
};

export const ALERT_SEVERITIES = {
    low: { label: 'Low', color: '#22C55E', bg: 'rgba(34, 197, 94, 0.2)' },
    medium: { label: 'Medium', color: '#F59E0B', bg: 'rgba(245, 158, 11, 0.2)' },
    high: { label: 'High', color: '#EF4444', bg: 'rgba(239, 68, 68, 0.2)' },
    critical: { label: 'Critical', color: '#DC2626', bg: 'rgba(220, 38, 38, 0.2)' }
};

export const ROUTE_COLORS = {
    'METRO-BLUE': '#3B82F6',
    'METRO-RED': '#EF4444',
    'BUS-101': '#22C55E',
    'BUS-202': '#F59E0B',
    'BUS-303': '#8B5CF6',
    'AUTO-NORTH': '#EC4899',
    'AUTO-SOUTH': '#14B8A6',
    'AUTO-WEST': '#F97316'
};

export const DEFAULT_MAP_CENTER = [28.6139, 77.2090]; // Central Station
export const DEFAULT_MAP_ZOOM = 13;
