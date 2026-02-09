import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Sidebar from './components/Sidebar'
import Header from './components/Header'
import RoutePlanner from './pages/RoutePlanner'
import NetworkMap from './pages/NetworkMap'
import Alerts from './pages/Alerts'
import AdminSimulator from './pages/AdminSimulator'
import { WebSocketProvider } from './hooks/useWebSocket'

function App() {
    return (
        <WebSocketProvider>
            <Router>
                <div className="app-container">
                    <Sidebar />
                    <div className="main-content">
                        <Header />
                        <Routes>
                            <Route path="/" element={<RoutePlanner />} />
                            <Route path="/network" element={<NetworkMap />} />
                            <Route path="/alerts" element={<Alerts />} />
                            <Route path="/admin" element={<AdminSimulator />} />
                        </Routes>
                    </div>
                </div>
            </Router>
        </WebSocketProvider>
    )
}

export default App
