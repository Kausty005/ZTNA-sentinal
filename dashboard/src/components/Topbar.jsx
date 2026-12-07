import React from 'react';
import { Shield, RefreshCw, Radio, Lock } from 'lucide-react';
import { useZtna } from '../context/ZtnaContext';

export default function Topbar({ activeTab }) {
  const { connected, refreshData } = useZtna();

  const titles = {
    overview: 'Security Operations Center (SOC) Live Telemetry',
    topology: 'Software-Defined Micro-Segmentation Network Topology',
    auth_posture: 'Continuous Authentication & Endpoint Posture Assessment',
    simulator: 'Interactive Attack & Scenario Simulator',
    policies: 'Attribute-Based Access Control (ABAC) Policy Decision Engine',
    reports: 'NIST SP 800-207 Zero Trust Security & Performance Audit'
  };

  return (
    <header className="topbar">
      <div className="topbar-left">
        <h2 className="page-title">{titles[activeTab] || 'ZTNA Sentinel'}</h2>
        <div className="live-badge">
          <div className="live-pulse" />
          <span>{connected ? 'LIVE TELEMETRY STREAM' : 'POLLING MODE'}</span>
        </div>
      </div>

      <div className="topbar-right">
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          background: 'rgba(255,255,255,0.04)',
          border: '1px solid var(--border-subtle)',
          padding: '6px 12px',
          borderRadius: '8px',
          fontSize: '0.8rem',
          color: 'var(--text-muted)'
        }}>
          <Lock size={14} color="#34d399" />
          <span>PDP / PEP Gateway: <strong>Enforced</strong></span>
        </div>

        <button 
          className="btn-secondary"
          onClick={refreshData}
          title="Refresh Telemetry Snapshot"
        >
          <RefreshCw size={14} />
          <span>Sync</span>
        </button>

        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '10px',
          paddingLeft: '10px',
          borderLeft: '1px solid var(--border-subtle)'
        }}>
          <div style={{
            width: '32px',
            height: '32px',
            borderRadius: '50%',
            background: 'linear-gradient(135deg, #06b6d4, #3b82f6)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontWeight: 700,
            fontSize: '0.82rem',
            color: '#fff'
          }}>
            SA
          </div>
          <div style={{ display: 'flex', flexDirection: 'column' }}>
            <span style={{ fontSize: '0.82rem', fontWeight: 600, color: '#fff' }}>SecOps Admin</span>
            <span style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>Zero-Trust Root</span>
          </div>
        </div>
      </div>
    </header>
  );
}
