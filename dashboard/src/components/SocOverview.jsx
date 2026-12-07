import React, { useState } from 'react';
import { 
  ShieldCheck, 
  ShieldAlert, 
  Cpu, 
  Activity, 
  Users, 
  AlertOctagon, 
  CheckCircle2, 
  XCircle, 
  Clock, 
  Filter,
  Check
} from 'lucide-react';
import { useZtna } from '../context/ZtnaContext';

export default function SocOverview({ setActiveTab }) {
  const { stats, auditLogs, threatAlerts, clearQuarantine } = useZtna();
  const [filterDecision, setFilterDecision] = useState('ALL');

  const filteredLogs = auditLogs.filter(log => {
    if (filterDecision === 'ALL') return true;
    return log.decision === filterDecision;
  });

  const getDecisionBadge = (decision) => {
    switch (decision) {
      case 'ALLOW':
        return <span className="badge badge-allow"><CheckCircle2 size={12} /> ALLOW</span>;
      case 'DENY':
        return <span className="badge badge-deny"><XCircle size={12} /> DENY</span>;
      case 'STEP_UP_MFA':
        return <span className="badge badge-stepup"><Clock size={12} /> STEP-UP MFA</span>;
      case 'QUARANTINE':
        return <span className="badge badge-quarantine"><AlertOctagon size={12} /> QUARANTINE</span>;
      default:
        return <span className="badge">{decision}</span>;
    }
  };

  return (
    <div style={{ padding: '24px 28px' }}>
      {/* KPI Cards Grid */}
      <div className="kpi-grid">
        <div className="glass-card kpi-card">
          <div>
            <div className="kpi-label">Access Requests</div>
            <div className="kpi-value">{stats.total_requests}</div>
            <div className="kpi-subtext" style={{ color: '#34d399' }}>
              ↑ 100% continuous verification
            </div>
          </div>
          <div className="kpi-icon" style={{ background: 'rgba(6, 182, 212, 0.15)', color: '#06b6d4' }}>
            <Activity size={22} />
          </div>
        </div>

        <div className="glass-card kpi-card">
          <div>
            <div className="kpi-label">Blocked Threats</div>
            <div className="kpi-value" style={{ color: '#f87171' }}>{stats.blocked_attacks}</div>
            <div className="kpi-subtext">Lateral breaches & rogue auth</div>
          </div>
          <div className="kpi-icon" style={{ background: 'rgba(239, 68, 68, 0.15)', color: '#ef4444' }}>
            <ShieldAlert size={22} />
          </div>
        </div>

        <div className="glass-card kpi-card">
          <div>
            <div className="kpi-label">Avg Dynamic Trust</div>
            <div className="kpi-value" style={{ color: '#38bdf8' }}>{stats.avg_trust_score} <span style={{ fontSize: '1rem', color: 'var(--text-dim)' }}>/ 100</span></div>
            <div className="kpi-subtext">Decays over idle session time</div>
          </div>
          <div className="kpi-icon" style={{ background: 'rgba(59, 130, 246, 0.15)', color: '#3b82f6' }}>
            <ShieldCheck size={22} />
          </div>
        </div>

        <div className="glass-card kpi-card">
          <div>
            <div className="kpi-label">Active Micro-Perimeters</div>
            <div className="kpi-value" style={{ color: '#34d399' }}>5 Zones</div>
            <div className="kpi-subtext">Zero Trust Software-Defined</div>
          </div>
          <div className="kpi-icon" style={{ background: 'rgba(16, 185, 129, 0.15)', color: '#10b981' }}>
            <Cpu size={22} />
          </div>
        </div>
      </div>

      {/* Main Split: Live Audit Stream + Threat Panel */}
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '22px' }}>
        
        {/* Left Column: Live Access Decision Audit Stream */}
        <div className="glass-card" style={{ padding: '20px 22px' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
            <div>
              <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#fff' }}>Continuous Decision Audit Trail</h3>
              <p style={{ fontSize: '0.78rem', color: 'var(--text-dim)' }}>Every API request evaluated against Identity + Posture + Context</p>
            </div>
            
            {/* Filter buttons */}
            <div style={{ display: 'flex', gap: '6px', background: 'rgba(0,0,0,0.3)', padding: '4px', borderRadius: '8px' }}>
              {['ALL', 'ALLOW', 'DENY', 'STEP_UP_MFA', 'QUARANTINE'].map(f => (
                <button
                  key={f}
                  onClick={() => setFilterDecision(f)}
                  style={{
                    border: 'none',
                    background: filterDecision === f ? 'rgba(255,255,255,0.12)' : 'transparent',
                    color: filterDecision === f ? '#fff' : 'var(--text-dim)',
                    fontSize: '0.72rem',
                    padding: '4px 8px',
                    borderRadius: '5px',
                    cursor: 'pointer',
                    fontWeight: 600
                  }}
                >
                  {f}
                </button>
              ))}
            </div>
          </div>

          <div style={{ overflowX: 'auto', maxHeight: '420px', overflowY: 'auto' }}>
            <table className="ztna-table">
              <thead>
                <tr>
                  <th>Time</th>
                  <th>Identity & Role</th>
                  <th>Resource Target</th>
                  <th>Decision</th>
                  <th>Trust</th>
                  <th>Rationale</th>
                </tr>
              </thead>
              <tbody>
                {filteredLogs.length === 0 ? (
                  <tr>
                    <td colSpan="6" style={{ textAlign: 'center', padding: '30px', color: 'var(--text-dim)' }}>
                      No audit events match current filter
                    </td>
                  </tr>
                ) : (
                  filteredLogs.map(log => (
                    <tr key={log.id}>
                      <td className="font-mono" style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>
                        {log.time_str || new Date(log.timestamp * 1000).toLocaleTimeString()}
                      </td>
                      <td>
                        <div style={{ fontWeight: 600, color: '#fff' }}>{log.username}</div>
                        <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>{log.role} • {log.source_ip}</div>
                      </td>
                      <td className="font-mono" style={{ fontSize: '0.75rem', color: 'var(--text-cyan)' }}>
                        {log.resource}
                      </td>
                      <td>{getDecisionBadge(log.decision)}</td>
                      <td>
                        <span style={{
                          fontWeight: 700,
                          color: log.trust_score >= 80 ? '#34d399' : log.trust_score >= 60 ? '#fbbf24' : '#f87171'
                        }}>
                          {log.trust_score}
                        </span>
                      </td>
                      <td style={{ fontSize: '0.76rem', maxWidth: '240px', lineHeight: '1.3' }}>
                        {log.reason}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* Right Column: Active SIEM Threat Alerts & Simulator Quick Launch */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '22px' }}>
          
          {/* Quick Scenario Tester Callout */}
          <div className="glass-card" style={{
            background: 'linear-gradient(135deg, rgba(6, 182, 212, 0.12) 0%, rgba(59, 130, 246, 0.08) 100%)',
            borderColor: 'rgba(6, 182, 212, 0.3)'
          }}>
            <h4 style={{ fontSize: '0.92rem', fontWeight: 700, color: '#fff', marginBottom: '6px' }}>
              ⚡ Interactive Evaluation Simulator
            </h4>
            <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: '14px' }}>
              Demonstrate lateral movement breaches, trust score decay, and brute-force mitigation in 1 click for college evaluation.
            </p>
            <button 
              className="btn-primary" 
              onClick={() => setActiveTab('simulator')}
              style={{ width: '100%', justifyContent: 'center' }}
            >
              Launch Attack & Access Simulator
            </button>
          </div>

          {/* Active SIEM Alerts Panel */}
          <div className="glass-card" style={{ flex: 1 }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <AlertOctagon size={18} color="#ef4444" />
                <h4 style={{ fontSize: '0.92rem', fontWeight: 700, color: '#fff' }}>SIEM Threat Telemetry</h4>
              </div>
              <span style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>{threatAlerts.length} Active</span>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', maxHeight: '310px', overflowY: 'auto' }}>
              {threatAlerts.length === 0 ? (
                <div style={{ textAlign: 'center', padding: '30px 10px', color: 'var(--text-dim)', fontSize: '0.8rem' }}>
                  <Check size={28} color="#10b981" style={{ margin: '0 auto 8px', display: 'block' }} />
                  Zero active intrusions. Micro-perimeters secure.
                </div>
              ) : (
                threatAlerts.map(alert => (
                  <div key={alert.id} style={{
                    padding: '12px',
                    borderRadius: '8px',
                    background: 'rgba(239, 68, 68, 0.08)',
                    border: '1px solid rgba(239, 68, 68, 0.25)'
                  }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '4px' }}>
                      <span style={{ fontSize: '0.75rem', fontWeight: 700, color: '#f87171' }}>
                        {alert.threat_type}
                      </span>
                      <span className="badge badge-deny" style={{ fontSize: '0.65rem' }}>
                        {alert.severity}
                      </span>
                    </div>
                    <p style={{ fontSize: '0.75rem', color: 'var(--text-main)', marginBottom: '6px' }}>
                      {alert.description}
                    </p>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                      <span style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>
                        Source: {alert.source_ip}
                      </span>
                      <button 
                        onClick={() => clearQuarantine(alert.source_ip)}
                        style={{
                          background: 'transparent',
                          border: 'none',
                          color: '#38bdf8',
                          fontSize: '0.7rem',
                          cursor: 'pointer',
                          textDecoration: 'underline'
                        }}
                      >
                        Lift Quarantine
                      </button>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>

        </div>

      </div>
    </div>
  );
}
