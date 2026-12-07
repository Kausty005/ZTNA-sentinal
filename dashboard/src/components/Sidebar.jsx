import React from 'react';
import { 
  ShieldCheck, 
  Activity, 
  Network, 
  Laptop, 
  Sliders, 
  FileText, 
  Terminal, 
  AlertTriangle 
} from 'lucide-react';
import { useZtna } from '../context/ZtnaContext';

export default function Sidebar({ activeTab, setActiveTab }) {
  const { stats, threatAlerts } = useZtna();

  const navItems = [
    { id: 'overview', label: 'SOC Live Overview', icon: Activity },
    { id: 'topology', label: 'Micro-Segmentation Map', icon: Network, badge: stats.blocked_attacks > 0 ? `${stats.blocked_attacks} Blocked` : null },
    { id: 'auth_posture', label: 'Continuous Auth & Posture', icon: Laptop, badge: stats.active_sessions > 0 ? `${stats.active_sessions} Active` : null },
    { id: 'simulator', label: 'Attack & Access Simulator', icon: Terminal, highlight: true },
    { id: 'policies', label: 'Zero Trust Policy Engine', icon: Sliders },
    { id: 'reports', label: 'Compliance & Audit Reports', icon: FileText }
  ];

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <div className="logo-icon-wrapper">
          <ShieldCheck size={22} color="#06b6d4" />
        </div>
        <div className="logo-text">
          <h1>ZTNA SENTINEL</h1>
          <p>Zero Trust Architecture</p>
        </div>
      </div>

      <nav className="nav-menu">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
          return (
            <div
              key={item.id}
              className={`nav-item ${isActive ? 'active' : ''}`}
              onClick={() => setActiveTab(item.id)}
              style={item.highlight && !isActive ? { borderColor: 'rgba(6, 182, 212, 0.2)' } : {}}
            >
              <Icon size={18} color={isActive ? '#06b6d4' : '#94a3b8'} />
              <span style={{ flex: 1 }}>{item.label}</span>
              {item.badge && (
                <span style={{
                  fontSize: '0.68rem',
                  padding: '2px 6px',
                  borderRadius: '9999px',
                  background: item.id === 'topology' ? 'rgba(239, 68, 68, 0.2)' : 'rgba(6, 182, 212, 0.2)',
                  color: item.id === 'topology' ? '#f87171' : '#38bdf8',
                  fontWeight: 700
                }}>
                  {item.badge}
                </span>
              )}
            </div>
          );
        })}
      </nav>

      {/* Threat Bar Summary in Sidebar footer */}
      <div style={{
        padding: '16px 20px',
        borderTop: '1px solid var(--border-subtle)',
        background: 'rgba(0,0,0,0.2)'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '5px' }}>
            <AlertTriangle size={13} color="#f59e0b" /> Threat Level
          </span>
          <span style={{
            fontSize: '0.7rem',
            color: threatAlerts.length > 0 ? '#f87171' : '#34d399',
            fontWeight: 700
          }}>
            {threatAlerts.length > 0 ? 'ELEVATED' : 'NOMINAL'}
          </span>
        </div>
        <div style={{
          height: '6px',
          background: 'rgba(255,255,255,0.06)',
          borderRadius: '3px',
          overflow: 'hidden'
        }}>
          <div style={{
            width: threatAlerts.length > 0 ? '75%' : '20%',
            height: '100%',
            background: threatAlerts.length > 0 ? 'linear-gradient(90deg, #f59e0b, #ef4444)' : 'linear-gradient(90deg, #10b981, #06b6d4)',
            borderRadius: '3px'
          }} />
        </div>
        <div style={{ marginTop: '12px', fontSize: '0.72rem', color: 'var(--text-dim)', textAlign: 'center' }}>
          CDAC Sem 5 Cybersecurity
        </div>
      </div>
    </aside>
  );
}
