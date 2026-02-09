import { useLocation } from 'react-router-dom';
import { useWebSocket } from '../hooks/useWebSocket';
import { Bell, Wifi, WifiOff, Clock } from 'lucide-react';
import { format } from 'date-fns';
import './Header.css';

function Header() {
    const location = useLocation();
    const { isConnected, messages } = useWebSocket();

    const getPageTitle = () => {
        switch (location.pathname) {
            case '/': return 'Route Planner';
            case '/network': return 'Network Map';
            case '/alerts': return 'Live Alerts';
            case '/admin': return 'Admin Simulator';
            default: return 'TransitSync';
        }
    };

    const getPageDescription = () => {
        switch (location.pathname) {
            case '/': return 'Plan your multimodal journey across metro, bus, and last-mile services';
            case '/network': return 'View the entire transit network with real-time status';
            case '/alerts': return 'Active disruptions and reroute suggestions';
            case '/admin': return 'Simulate delays and disruptions for testing';
            default: return '';
        }
    };

    const recentAlerts = messages.filter(m => m.type === 'alert' || m.type === 'delay_update').slice(-3);

    return (
        <header className="page-header">
            <div className="header-content">
                <div className="header-left">
                    <h1 className="page-title">{getPageTitle()}</h1>
                    <p className="page-description">{getPageDescription()}</p>
                </div>

                <div className="header-right">
                    <div className="header-time">
                        <Clock size={16} />
                        <span>{format(new Date(), 'HH:mm:ss')}</span>
                    </div>

                    <div className="notification-bell">
                        <Bell size={20} />
                        {recentAlerts.length > 0 && (
                            <span className="notification-badge">{recentAlerts.length}</span>
                        )}
                    </div>

                    <div className={`live-status ${isConnected ? 'connected' : 'disconnected'}`}>
                        {isConnected ? <Wifi size={18} /> : <WifiOff size={18} />}
                        <span>{isConnected ? 'Live' : 'Offline'}</span>
                    </div>
                </div>
            </div>
        </header>
    );
}

export default Header;
