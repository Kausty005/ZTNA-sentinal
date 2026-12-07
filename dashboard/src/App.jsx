import React, { useState } from 'react';
import { ZtnaProvider } from './context/ZtnaContext';
import Sidebar from './components/Sidebar';
import Topbar from './components/Topbar';
import SocOverview from './components/SocOverview';
import TopologyMap from './components/TopologyMap';
import ContinuousAuthMonitor from './components/ContinuousAuthMonitor';
import SimulatorConsole from './components/SimulatorConsole';
import PolicyRulesEditor from './components/PolicyRulesEditor';
import SecurityReports from './components/SecurityReports';

export default function App() {
  const [activeTab, setActiveTab] = useState('overview');

  const renderTabContent = () => {
    switch (activeTab) {
      case 'overview':
        return <SocOverview setActiveTab={setActiveTab} />;
      case 'topology':
        return <TopologyMap />;
      case 'auth_posture':
        return <ContinuousAuthMonitor />;
      case 'simulator':
        return <SimulatorConsole />;
      case 'policies':
        return <PolicyRulesEditor />;
      case 'reports':
        return <SecurityReports />;
      default:
        return <SocOverview setActiveTab={setActiveTab} />;
    }
  };

  return (
    <ZtnaProvider>
      <div className="app-container">
        <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />
        <main className="main-content">
          <Topbar activeTab={activeTab} />
          {renderTabContent()}
        </main>
      </div>
    </ZtnaProvider>
  );
}
