import React, { useState } from 'react';
import { 
  Laptop, 
  ShieldCheck, 
  ShieldAlert, 
  Clock, 
  Lock, 
  Key, 
  RefreshCw, 
  AlertTriangle,
  UserCheck,
  CheckCircle2,
  XCircle,
  TrendingDown
} from 'lucide-react';
import { useZtna } from '../context/ZtnaContext';

export default function ContinuousAuthMonitor() {
  const { activeSessions, refreshData } = useZtna();
  const [selectedSession, setSelectedSession] = useState(null);
  const [mfaCode, setMfaCode] = useState('');
  const [mfaSuccessMsg, setMfaSuccessMsg] = useState('');

  const currentSelected = selectedSession || activeSessions[0] || null;

  const handleVerifyMfa = async () => {
    if (!currentSelected) return;
    try {
      const res = await fetch('http://localhost:8000/api/auth/mfa/verify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: currentSelected.username,
          mfa_code: mfaCode || '123456',
          session_id: currentSelected.session_id
        })
      });
      const data = await res.json();
      if (res.ok) {
        setMfaSuccessMsg(`Verified! Trust elevated to ${data.elevated_trust_score}`);
        await refreshData();
        setTimeout(() => setMfaSuccessMsg(''), 4000);
      } else {
        alert(data.detail || 'MFA Verification failed');
      }
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div style={{ padding: '24px 28px' }}>
      
      {/* Informational Callout */}
      <div className="glass-card" style={{ marginBottom: '22px', borderLeft: '4px solid #8b5cf6' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 700, color: '#fff', marginBottom: '4px' }}>
          Continuous Authentication & Dynamic Trust Decay Monitor
        </h3>
        <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
          Zero Trust rejects static 8-hour sessions. As a user session sits idle, trust decays continuously. 
          If trust drops below sensitive thresholds, step-up MFA or re-verification is enforced automatically on the next access request.
        </p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr', gap: '22px' }}>
        
        {/* Left: Active Continuous Sessions Table */}
        <div className="glass-card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
            <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: '#fff', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <UserCheck size={18} color="#06b6d4" /> Active Authenticated Sessions
            </h4>
            <span style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>
              {activeSessions.length} Active Sessions
            </span>
          </div>

          <div style={{ maxHeight: '420px', overflowY: 'auto' }}>
            <table className="ztna-table">
              <thead>
                <tr>
                  <th>Identity</th>
                  <th>Hardware Device</th>
                  <th>Dynamic Trust</th>
                  <th>MFA State</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {activeSessions.length === 0 ? (
                  <tr>
                    <td colSpan="5" style={{ textAlign: 'center', padding: '30px', color: 'var(--text-dim)' }}>
                      No active sessions currently authenticated
                    </td>
                  </tr>
                ) : (
                  activeSessions.map(sess => {
                    const isSelected = currentSelected && currentSelected.session_id === sess.session_id;
                    return (
                      <tr 
                        key={sess.session_id}
                        onClick={() => setSelectedSession(sess)}
                        style={{
                          background: isSelected ? 'rgba(6, 182, 212, 0.08)' : 'transparent',
                          cursor: 'pointer'
                        }}
                      >
                        <td>
                          <div style={{ fontWeight: 600, color: '#fff' }}>{sess.username}</div>
                          <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>{sess.role}</div>
                        </td>
                        <td className="font-mono" style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                          {sess.device_id}
                        </td>
                        <td>
                          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                            <span style={{
                              fontWeight: 800,
                              color: sess.current_trust_score >= 80 ? '#34d399' : sess.current_trust_score >= 60 ? '#fbbf24' : '#f87171'
                            }}>
                              {sess.current_trust_score}
                            </span>
                            <TrendingDown size={12} color="var(--text-dim)" />
                          </div>
                        </td>
                        <td>
                          {sess.mfa_verified ? (
                            <span className="badge badge-compliant">VERIFIED</span>
                          ) : (
                            <span className="badge badge-stepup">REQUIRED</span>
                          )}
                        </td>
                        <td>
                          <button 
                            className="btn-secondary" 
                            style={{ padding: '4px 8px', fontSize: '0.72rem' }}
                            onClick={(e) => {
                              e.stopPropagation();
                              setSelectedSession(sess);
                            }}
                          >
                            Inspect
                          </button>
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* Right: Selected Session Posture & Step-Up MFA Dialog */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '18px' }}>
          {currentSelected ? (
            <div className="glass-card">
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
                <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: '#fff' }}>
                  Endpoint Posture Assessment
                </h4>
                <span className="badge badge-compliant">Hardware Bound</span>
              </div>

              <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '16px', padding: '12px', background: 'rgba(0,0,0,0.2)', borderRadius: '8px' }}>
                <div style={{ width: '40px', height: '40px', borderRadius: '8px', background: 'rgba(6, 182, 212, 0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#06b6d4' }}>
                  <Laptop size={22} />
                </div>
                <div>
                  <div style={{ fontWeight: 700, color: '#fff', fontSize: '0.88rem' }}>{currentSelected.device_id}</div>
                  <div style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>Bound to: {currentSelected.username} ({currentSelected.role})</div>
                </div>
              </div>

              {/* Posture Checklist */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginBottom: '18px' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.8rem', padding: '6px 10px', background: 'rgba(255,255,255,0.02)', borderRadius: '6px' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Disk Encryption (BitLocker / FileVault)</span>
                  <span style={{ color: '#34d399', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '4px' }}>
                    <CheckCircle2 size={13} /> Active
                  </span>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.8rem', padding: '6px 10px', background: 'rgba(255,255,255,0.02)', borderRadius: '6px' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Antivirus & EDR Agent</span>
                  <span style={{ color: '#34d399', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '4px' }}>
                    <CheckCircle2 size={13} /> Running
                  </span>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.8rem', padding: '6px 10px', background: 'rgba(255,255,255,0.02)', borderRadius: '6px' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Host Firewall</span>
                  <span style={{ color: '#34d399', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '4px' }}>
                    <CheckCircle2 size={13} /> Enforced
                  </span>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.8rem', padding: '6px 10px', background: 'rgba(255,255,255,0.02)', borderRadius: '6px' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Enterprise MDM Managed</span>
                  <span style={{ color: '#34d399', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '4px' }}>
                    <CheckCircle2 size={13} /> Enrolled
                  </span>
                </div>
              </div>

              {/* Step-Up MFA Challenge Emulator */}
              <div style={{
                padding: '14px',
                background: 'rgba(6, 182, 212, 0.05)',
                border: '1px solid rgba(6, 182, 212, 0.25)',
                borderRadius: '8px'
              }}>
                <div style={{ fontSize: '0.82rem', fontWeight: 700, color: '#fff', marginBottom: '4px', display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <Key size={14} color="#06b6d4" /> Step-Up Multi-Factor Verification
                </div>
                <div style={{ fontSize: '0.72rem', color: 'var(--text-dim)', marginBottom: '10px' }}>
                  Re-elevate trust score for access to Tier 4/5 sensitive workloads.
                </div>
                
                <div style={{ display: 'flex', gap: '8px' }}>
                  <input 
                    type="text" 
                    placeholder="Enter code: 123456" 
                    value={mfaCode}
                    onChange={e => setMfaCode(e.target.value)}
                    style={{
                      flex: 1,
                      background: '#090d16',
                      border: '1px solid var(--border-subtle)',
                      borderRadius: '6px',
                      padding: '8px 10px',
                      color: '#fff',
                      fontSize: '0.82rem',
                      fontFamily: 'var(--font-mono)'
                    }}
                  />
                  <button className="btn-primary" onClick={handleVerifyMfa}>
                    Verify MFA
                  </button>
                </div>
                {mfaSuccessMsg && (
                  <div style={{ fontSize: '0.75rem', color: '#34d399', marginTop: '8px', fontWeight: 600 }}>
                    {mfaSuccessMsg}
                  </div>
                )}
              </div>

            </div>
          ) : (
            <div className="glass-card" style={{ textAlign: 'center', padding: '40px', color: 'var(--text-dim)' }}>
              Select a session to inspect posture
            </div>
          )}
        </div>

      </div>

    </div>
  );
}
