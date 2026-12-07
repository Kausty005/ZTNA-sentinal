import React, { useState } from 'react';
import { 
  Network, 
  ShieldCheck, 
  ShieldAlert, 
  ArrowRight, 
  Lock, 
  Unlock, 
  Database, 
  Laptop, 
  Server, 
  Globe, 
  Key,
  Play
} from 'lucide-react';
import { useZtna } from '../context/ZtnaContext';

export default function TopologyMap() {
  const { trafficFlows, refreshData } = useZtna();
  const [sourceZone, setSourceZone] = useState('USER_CORPORATE');
  const [destZone, setDestZone] = useState('FINANCE_ZONE');
  const [attachToken, setAttachToken] = useState(false);
  const [simulating, setSimulating] = useState(false);

  const zones = [
    { id: 'DMZ_PUBLIC', name: 'Edge DMZ', subnet: '10.0.1.0/24', icon: Globe, color: '#38bdf8', tier: 'Tier 1' },
    { id: 'USER_CORPORATE', name: 'Corporate Endpoints', subnet: '10.0.2.0/24', icon: Laptop, color: '#818cf8', tier: 'Tier 2' },
    { id: 'HR_ZONE', name: 'HR & Payroll Zone', subnet: '10.0.3.0/24', icon: Database, color: '#34d399', tier: 'Tier 3' },
    { id: 'FINANCE_ZONE', name: 'Treasury & Ledger', subnet: '10.0.4.0/24', icon: Lock, color: '#fbbf24', tier: 'Tier 4' },
    { id: 'ADMIN_CORE', name: 'Admin / K8s Core', subnet: '10.0.5.0/24', icon: Server, color: '#f87171', tier: 'Tier 5' }
  ];

  const handleTestFlow = async () => {
    setSimulating(true);
    try {
      await fetch(`http://localhost:8000/api/network/simulate-flow?source_zone=${sourceZone}&dest_zone=${destZone}&has_token=${attachToken}&trust_score=${attachToken ? 88.0 : 0.0}`, {
        method: 'POST'
      });
      await refreshData();
    } catch (e) {
      console.error(e);
    } finally {
      setSimulating(false);
    }
  };

  return (
    <div style={{ padding: '24px 28px' }}>
      
      {/* Top Banner Explaining Micro-segmentation */}
      <div className="glass-card" style={{ marginBottom: '22px', borderLeft: '4px solid var(--accent-cyan)' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 700, color: '#fff', marginBottom: '4px' }}>
          Software-Defined Micro-Segmentation & Lateral Movement Defense
        </h3>
        <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
          Unlike traditional flat corporate networks where an attacker in Workstations can laterally scan Finance and Admin databases, 
          Zero Trust enforces cryptographically verified micro-perimeters around each enterprise tier. 
          Unbrokered lateral movement is automatically blocked.
        </p>
      </div>

      {/* Visual Network Architecture Diagram */}
      <div className="glass-card" style={{ padding: '28px', marginBottom: '24px', position: 'relative', overflow: 'hidden' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '20px' }}>
          <span style={{ fontSize: '0.82rem', fontWeight: 700, textTransform: 'uppercase', color: 'var(--text-dim)', letterSpacing: '0.05em' }}>
            Enterprise Micro-Segment Architecture
          </span>
          <span className="badge badge-allow">
            <ShieldCheck size={12} /> Software-Defined Perimeters Active
          </span>
        </div>

        {/* 5-Zone Grid */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '16px', position: 'relative', zIndex: 2 }}>
          {zones.map(z => {
            const Icon = z.icon;
            const isSource = sourceZone === z.id;
            const isDest = destZone === z.id;
            return (
              <div 
                key={z.id}
                style={{
                  background: isSource 
                    ? 'rgba(6, 182, 212, 0.15)' 
                    : isDest 
                    ? 'rgba(245, 158, 11, 0.15)' 
                    : 'rgba(15, 20, 31, 0.7)',
                  border: `1px solid ${isSource ? '#06b6d4' : isDest ? '#f59e0b' : 'rgba(255,255,255,0.08)'}`,
                  borderRadius: '10px',
                  padding: '16px',
                  textAlign: 'center',
                  boxShadow: isSource || isDest ? '0 0 15px rgba(6, 182, 212, 0.2)' : 'none',
                  transition: 'all 0.2s ease'
                }}
              >
                <div style={{
                  width: '38px',
                  height: '38px',
                  borderRadius: '8px',
                  background: `${z.color}20`,
                  color: z.color,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  margin: '0 auto 10px'
                }}>
                  <Icon size={20} />
                </div>
                <div style={{ fontSize: '0.85rem', fontWeight: 700, color: '#fff', marginBottom: '2px' }}>{z.name}</div>
                <div className="font-mono" style={{ fontSize: '0.72rem', color: z.color, marginBottom: '6px' }}>{z.subnet}</div>
                <span style={{ fontSize: '0.68rem', padding: '2px 6px', borderRadius: '4px', background: 'rgba(255,255,255,0.05)', color: 'var(--text-dim)' }}>
                  {z.tier}
                </span>
              </div>
            );
          })}
        </div>

        {/* Central PEP Gateway Bar */}
        <div style={{
          marginTop: '22px',
          padding: '14px 20px',
          borderRadius: '8px',
          background: 'rgba(6, 182, 212, 0.08)',
          border: '1px dashed rgba(6, 182, 212, 0.35)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <ShieldCheck size={20} color="#06b6d4" />
            <div>
              <div style={{ fontSize: '0.82rem', fontWeight: 700, color: '#fff' }}>
                ZTNA Policy Enforcement Point (PEP) Gateway Broker
              </div>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>
                Intercepts all East-West & North-South inter-zone packets • Requires cryptographically signed ZTNA token
              </div>
            </div>
          </div>
          <span className="badge badge-compliant">100% Brokered</span>
        </div>
      </div>

      {/* Split: Interactive Flow Simulator + Live Traffic History */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '22px' }}>
        
        {/* Left: Test Packet Injector */}
        <div className="glass-card">
          <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: '#fff', marginBottom: '14px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Play size={16} color="#06b6d4" /> Test Micro-Segment Packet
          </h4>

          <div style={{ marginBottom: '12px' }}>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Source Zone</label>
            <select 
              value={sourceZone} 
              onChange={e => setSourceZone(e.target.value)}
              style={{
                width: '100%',
                background: '#090d16',
                border: '1px solid var(--border-subtle)',
                color: '#fff',
                padding: '8px 10px',
                borderRadius: '6px',
                fontSize: '0.82rem'
              }}
            >
              {zones.map(z => (
                <option key={z.id} value={z.id}>{z.name} ({z.subnet})</option>
              ))}
            </select>
          </div>

          <div style={{ marginBottom: '14px' }}>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Target Zone</label>
            <select 
              value={destZone} 
              onChange={e => setDestZone(e.target.value)}
              style={{
                width: '100%',
                background: '#090d16',
                border: '1px solid var(--border-subtle)',
                color: '#fff',
                padding: '8px 10px',
                borderRadius: '6px',
                fontSize: '0.82rem'
              }}
            >
              {zones.map(z => (
                <option key={z.id} value={z.id}>{z.name} ({z.subnet})</option>
              ))}
            </select>
          </div>

          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            marginBottom: '16px',
            padding: '10px',
            background: 'rgba(0,0,0,0.2)',
            borderRadius: '6px'
          }}>
            <input 
              type="checkbox" 
              id="tokenToggle" 
              checked={attachToken} 
              onChange={e => setAttachToken(e.target.checked)} 
            />
            <label htmlFor="tokenToggle" style={{ fontSize: '0.78rem', color: 'var(--text-muted)', cursor: 'pointer' }}>
              Attach Validated ZTNA Token (Trust = 88)
            </label>
          </div>

          <button 
            className="btn-primary" 
            onClick={handleTestFlow}
            disabled={simulating}
            style={{ width: '100%', justifyContent: 'center' }}
          >
            {simulating ? 'Evaluating...' : 'Transmit Inter-Zone Packet'}
          </button>
          
          <p style={{ fontSize: '0.72rem', color: 'var(--text-dim)', marginTop: '10px', textAlign: 'center' }}>
            Sending without token simulates lateral traversal attempt.
          </p>
        </div>

        {/* Right: Live Packet Inspection Table */}
        <div className="glass-card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
            <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: '#fff' }}>
              Real-Time Inter-Zone Traffic Flow Inspector
            </h4>
            <span style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>
              {trafficFlows.length} Inspected Flows
            </span>
          </div>

          <div style={{ maxHeight: '360px', overflowY: 'auto' }}>
            <table className="ztna-table">
              <thead>
                <tr>
                  <th>Timestamp</th>
                  <th>Source → Target Zone</th>
                  <th>Target Port</th>
                  <th>Gateway Action</th>
                  <th>Enforcement Rationale</th>
                </tr>
              </thead>
              <tbody>
                {trafficFlows.length === 0 ? (
                  <tr>
                    <td colSpan="5" style={{ textAlign: 'center', padding: '30px', color: 'var(--text-dim)' }}>
                      No traffic flows recorded yet
                    </td>
                  </tr>
                ) : (
                  trafficFlows.map(flow => (
                    <tr key={flow.id}>
                      <td className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>
                        {new Date(flow.timestamp * 1000).toLocaleTimeString()}
                      </td>
                      <td style={{ fontSize: '0.78rem' }}>
                        <span style={{ color: '#fff', fontWeight: 600 }}>{flow.source_zone}</span>
                        <ArrowRight size={11} style={{ margin: '0 5px', color: 'var(--text-dim)', verticalAlign: 'middle' }} />
                        <span style={{ color: 'var(--text-cyan)', fontWeight: 600 }}>{flow.dest_zone}</span>
                      </td>
                      <td className="font-mono" style={{ fontSize: '0.75rem' }}>
                        :{flow.port}
                      </td>
                      <td>
                        {flow.allowed ? (
                          <span className="badge badge-allow">FORWARDED</span>
                        ) : (
                          <span className="badge badge-deny">BLOCKED LATERAL</span>
                        )}
                      </td>
                      <td style={{ fontSize: '0.75rem', maxWidth: '260px' }}>
                        {flow.reason}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

      </div>

    </div>
  );
}
