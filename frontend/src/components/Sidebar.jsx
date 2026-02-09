import { NavLink } from 'react-router-dom';
import { Map, Navigation, AlertTriangle, Settings, Train, Bus, Car } from 'lucide-react';
import { useWebSocket } from '../hooks/useWebSocket';
import './Sidebar.css';

function Sidebar() {
    const { isConnected } = useWebSocket();

    const navItems = [
        { path: '/', icon: Navigation, label: 'Route Planner' },
        { path: '/network', icon: Map, label: 'Network Map' },
        { path: '/alerts', icon: AlertTriangle, label: 'Alerts' },
        { path: '/admin', icon: Settings, label: 'Admin Simulator' }
    ];

    return (
        <aside className="sidebar">
            <div className="sidebar-header">
                <div className="logo">
                    <div className="logo-icon">
                        <Train size={24} />
                    </div>
                    <span className="logo-text">TransitSync</span>
                </div>
            </div>

            <nav className="sidebar-nav">
                {navItems.map((item) => (
                    <NavLink
                        key={item.path}
                        to={item.path}
                        className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
                    >
                        <item.icon size={20} />
                        <span>{item.label}</span>
                    </NavLink>
                ))}
            </nav>

            <div className="sidebar-footer">
                <div className="mode-indicators">
                    <div className="mode-badge metro">
                        <Train size={14} />
                        <span>Metro</span>
                    </div>
                    <div className="mode-badge bus">
                        <Bus size={14} />
                        <span>Bus</span>
                    </div>
                    <div className="mode-badge lastmile">
                        <Car size={14} />
                        <span>Auto</span>
                    </div>
                </div>

                <div className={`connection-status ${isConnected ? 'connected' : 'disconnected'}`}>
                    <span className="status-dot"></span>
                    <span>{isConnected ? 'Live' : 'Offline'}</span>
                </div>
            </div>
        </aside>
    );
}

export default Sidebar;
