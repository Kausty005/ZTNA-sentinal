import React, { useState } from 'react';
import { Sliders, Plus, ShieldCheck, Lock, CheckCircle2, XCircle } from 'lucide-react';
import { useZtna } from '../context/ZtnaContext';

export default function PolicyRulesEditor() {
  const { policies, refreshData } = useZtna();
  const [showAddModal, setShowAddModal] = useState(false);
  const [newPolicy, setNewPolicy] = useState({
    id: `POL-${Math.floor(Math.random() * 900 + 100)}`,
    resource: '/api/protected/research/vault',
    zone: 'ADMIN_CORE',
    min_trust: 85,
    required_roles: ['ADMIN'],
    require_mfa: true,
    require_compliant_device: true,
    sensitivity: 'CONFIDENTIAL',
    description: 'R&D Intellectual Property Vault'
  });

  const handleCreatePolicy = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch('http://localhost:8000/api/policies', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newPolicy)
      });
      if (res.ok) {
        setShowAddModal(false);
        await refreshData();
      }
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div style={{ padding: '24px 28px' }}>
      
      {/* Intro Banner */}
      <div className="glass-card" style={{ marginBottom: '22px', borderLeft: '4px solid #3b82f6' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 700, color: '#fff', marginBottom: '4px' }}>
          Attribute-Based Access Control (ABAC) Policy Decision Engine
        </h3>
        <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
          Zero Trust replaces perimeter firewalls with fine-grained software policies. 
          Each resource specifies the exact required roles, device posture health, MFA condition, and minimum dynamic trust score.
        </p>
      </div>

      <div className="glass-card">
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
          <div>
            <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: '#fff' }}>Active Zero-Trust Security Policies</h4>
            <span style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>Default-Deny Model Active</span>
          </div>

          <button className="btn-primary" onClick={() => setShowAddModal(true)}>
            <Plus size={14} />
            <span>Create Zero-Trust Policy</span>
          </button>
        </div>

        <div style={{ overflowX: 'auto' }}>
          <table className="ztna-table">
            <thead>
              <tr>
                <th>Policy ID</th>
                <th>Target Resource</th>
                <th>Micro-Segment Zone</th>
                <th>Sensitivity</th>
                <th>Min Trust Score</th>
                <th>Required Roles</th>
                <th>Posture & MFA</th>
              </tr>
            </thead>
            <tbody>
              {policies.map(p => (
                <tr key={p.id}>
                  <td className="font-mono" style={{ fontWeight: 700, color: '#38bdf8' }}>{p.id}</td>
                  <td className="font-mono" style={{ fontSize: '0.78rem', color: '#fff' }}>{p.resource}</td>
                  <td>
                    <span style={{ fontSize: '0.72rem', color: 'var(--text-dim)', fontWeight: 600 }}>
                      {p.zone}
                    </span>
                  </td>
                  <td>
                    <span style={{
                      fontSize: '0.7rem',
                      padding: '2px 8px',
                      borderRadius: '4px',
                      fontWeight: 700,
                      background: p.sensitivity === 'TOP_SECRET' ? 'rgba(239, 68, 68, 0.2)' : p.sensitivity === 'CRITICAL' ? 'rgba(245, 158, 11, 0.2)' : 'rgba(59, 130, 246, 0.2)',
                      color: p.sensitivity === 'TOP_SECRET' ? '#f87171' : p.sensitivity === 'CRITICAL' ? '#fbbf24' : '#60a5fa'
                    }}>
                      {p.sensitivity}
                    </span>
                  </td>
                  <td>
                    <span style={{ fontWeight: 800, color: '#34d399' }}>≥ {p.min_trust}</span>
                  </td>
                  <td>
                    <div style={{ display: 'flex', gap: '4px', flexWrap: 'wrap' }}>
                      {p.required_roles.map(r => (
                        <span key={r} style={{ fontSize: '0.68rem', padding: '1px 6px', background: 'rgba(255,255,255,0.06)', borderRadius: '4px', color: 'var(--text-main)' }}>
                          {r}
                        </span>
                      ))}
                    </div>
                  </td>
                  <td>
                    <div style={{ display: 'flex', gap: '10px', fontSize: '0.72rem' }}>
                      <span style={{ color: p.require_compliant_device ? '#34d399' : 'var(--text-dim)' }}>
                        {p.require_compliant_device ? '✓ Compliant Device' : 'Any Device'}
                      </span>
                      <span style={{ color: p.require_mfa ? '#fbbf24' : 'var(--text-dim)' }}>
                        {p.require_mfa ? '✓ MFA Enforced' : 'No MFA'}
                      </span>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Add Policy Modal */}
      {showAddModal && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0,0,0,0.7)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 100
        }}>
          <div className="glass-card" style={{ width: '480px', background: '#0f141f', border: '1px solid var(--border-active)' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#fff', marginBottom: '14px' }}>
              Add Zero Trust ABAC Policy
            </h3>
            <form onSubmit={handleCreatePolicy} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Resource URI</label>
                <input 
                  type="text" 
                  value={newPolicy.resource} 
                  onChange={e => setNewPolicy({ ...newPolicy, resource: e.target.value })}
                  style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                />
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
                <div>
                  <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Zone</label>
                  <select 
                    value={newPolicy.zone} 
                    onChange={e => setNewPolicy({ ...newPolicy, zone: e.target.value })}
                    style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                  >
                    <option value="DMZ_PUBLIC">DMZ_PUBLIC</option>
                    <option value="USER_CORPORATE">USER_CORPORATE</option>
                    <option value="HR_ZONE">HR_ZONE</option>
                    <option value="FINANCE_ZONE">FINANCE_ZONE</option>
                    <option value="ADMIN_CORE">ADMIN_CORE</option>
                  </select>
                </div>

                <div>
                  <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Min Trust Score</label>
                  <input 
                    type="number" 
                    value={newPolicy.min_trust} 
                    onChange={e => setNewPolicy({ ...newPolicy, min_trust: parseInt(e.target.value) })}
                    style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                  />
                </div>
              </div>

              <div style={{ display: 'flex', gap: '16px', margin: '6px 0' }}>
                <label style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                  <input 
                    type="checkbox" 
                    checked={newPolicy.require_compliant_device} 
                    onChange={e => setNewPolicy({ ...newPolicy, require_compliant_device: e.target.checked })} 
                  />
                  Require Compliant Device
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                  <input 
                    type="checkbox" 
                    checked={newPolicy.require_mfa} 
                    onChange={e => setNewPolicy({ ...newPolicy, require_mfa: e.target.checked })} 
                  />
                  Require Step-Up MFA
                </label>
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px', marginTop: '10px' }}>
                <button type="button" className="btn-secondary" onClick={() => setShowAddModal(false)}>
                  Cancel
                </button>
                <button type="submit" className="btn-primary">
                  Deploy Policy
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

    </div>
  );
}
