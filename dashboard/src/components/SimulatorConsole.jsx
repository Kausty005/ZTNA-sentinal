import React from 'react';
import { 
  Play, 
  ShieldCheck, 
  ShieldAlert, 
  Clock, 
  AlertTriangle, 
  Network, 
  Terminal, 
  CheckCircle2, 
  XCircle,
  Globe,
  Flame,
  Laptop
} from 'lucide-react';
import { useZtna } from '../context/ZtnaContext';

export default function SimulatorConsole() {
  const { runScenario, scenarioRunning, lastScenarioResult } = useZtna();

  const scenarios = [
    {
      id: 'legitimate',
      title: '1. Legitimate Enterprise Access',
      subtitle: 'Compliant Workstation + Verified Identity',
      icon: ShieldCheck,
      color: '#34d399',
      description: 'Bob (Finance) requests /api/protected/finance/accounts from a healthy managed laptop with full BitLocker and active EDR.',
      expected: 'Decision: ALLOW (Trust Score ~88). Micro-segmentation forwards packet to Finance Zone.'
    },
    {
      id: 'trust_decay',
      title: '2. Continuous Verification & Trust Decay',
      subtitle: 'Simulated 30-min Inactive Session Aging',
      icon: Clock,
      color: '#818cf8',
      description: 'Simulates 30 minutes of idle session time without re-authentication. Trust score naturally decays below high-assurance threshold.',
      expected: 'Decision: STEP-UP MFA / DENY for critical /api/protected/finance/transfer (Requires >=88).'
    },
    {
      id: 'lateral_attack',
      title: '3. Lateral Movement Breach Attempt',
      subtitle: 'Compromised Workstation → Finance Core',
      icon: Network,
      color: '#ef4444',
      description: 'An attacker gains a foothold on a corporate workstation (10.0.2.199) and attempts direct lateral port traversal into the Finance DB (10.0.4.15).',
      expected: 'Decision: BLOCKED_LATERAL_BREACH. Gateway drops packet; SIEM logs Critical incident.'
    },
    {
      id: 'posture_degrade',
      title: '4. Device Posture Degradation',
      subtitle: 'Antivirus & Firewall Disabled Mid-Session',
      icon: Laptop,
      color: '#f59e0b',
      description: 'An active user turns off endpoint Defender/EDR and firewall or a rootkit is detected mid-session.',
      expected: 'Decision: QUARANTINE / DENY. Trust score plummets to 25. Active session instantly cut off.'
    },
    {
      id: 'brute_force',
      title: '5. Brute Force Credential Attack',
      subtitle: 'Automated Password Guessing Flood',
      icon: Flame,
      color: '#ef4444',
      description: 'Malicious actor sends 4 rapid failed password attempts against the Alice Admin account from external IP.',
      expected: 'Decision: BRUTE_FORCE_LOCKOUT. Account locked; Attacker IP auto-quarantined.'
    },
    {
      id: 'impossible_travel',
      title: '6. Impossible Travel Anomaly',
      subtitle: 'US → Japan Geo-velocity Violation',
      icon: Globe,
      color: '#38bdf8',
      description: 'User logs in from New York, then 2 minutes later an access request originates from Tokyo, Japan (>5,000 km/h).',
      expected: 'Decision: IMPOSSIBLE_TRAVEL alert. Trust penalized by -50 points; Step-Up enforced.'
    }
  ];

  return (
    <div style={{ padding: '24px 28px' }}>
      
      {/* Intro Banner */}
      <div className="glass-card" style={{ marginBottom: '22px', borderLeft: '4px solid #06b6d4' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 700, color: '#fff', marginBottom: '4px' }}>
          Zero Trust Security Validation &amp; Attack Simulation Console
        </h3>
        <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
          Click any scenario below to trigger a live Zero Trust evaluation pipeline. 
          Watch the live audit logs, micro-segmentation packets, and SIEM alerts react in sub-second real time across the platform.
        </p>
      </div>

      {/* Scenarios Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '18px', marginBottom: '24px' }}>
        {scenarios.map(sc => {
          const Icon = sc.icon;
          return (
            <div 
              key={sc.id} 
              className="glass-card" 
              style={{
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                padding: '20px',
                border: '1px solid rgba(255,255,255,0.08)'
              }}
            >
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '10px' }}>
                  <div style={{
                    width: '38px',
                    height: '38px',
                    borderRadius: '8px',
                    background: `${sc.color}20`,
                    color: sc.color,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center'
                  }}>
                    <Icon size={20} />
                  </div>
                  <div>
                    <h4 style={{ fontSize: '0.9rem', fontWeight: 700, color: '#fff' }}>{sc.title}</h4>
                    <span style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>{sc.subtitle}</span>
                  </div>
                </div>

                <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: '12px', lineHeight: '1.4' }}>
                  {sc.description}
                </p>

                <div style={{
                  padding: '8px 10px',
                  background: 'rgba(0,0,0,0.3)',
                  borderRadius: '6px',
                  fontSize: '0.72rem',
                  color: 'var(--text-dim)',
                  marginBottom: '16px'
                }}>
                  <strong style={{ color: sc.color }}>Expected:</strong> {sc.expected}
                </div>
              </div>

              <button
                className="btn-primary"
                onClick={() => runScenario(sc.id)}
                disabled={scenarioRunning}
                style={{
                  width: '100%',
                  justifyContent: 'center',
                  background: `linear-gradient(135deg, ${sc.color}dd, ${sc.color}99)`
                }}
              >
                <Play size={14} />
                <span>Execute Scenario</span>
              </button>
            </div>
          );
        })}
      </div>

      {/* Scenario Execution Result Terminal Box */}
      {lastScenarioResult && (
        <div className="glass-card" style={{
          background: 'rgba(9, 13, 22, 0.95)',
          border: '1px solid var(--border-active)',
          padding: '20px'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
            <span style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-cyan)', display: 'flex', alignItems: 'center', gap: '6px' }}>
              <Terminal size={16} /> Live Simulation Execution Output
            </span>
            <span className="badge badge-compliant">Telemetry Dispatched</span>
          </div>

          <pre className="font-mono" style={{
            fontSize: '0.78rem',
            color: '#34d399',
            background: 'rgba(0,0,0,0.4)',
            padding: '14px',
            borderRadius: '8px',
            overflowX: 'auto'
          }}>
            {JSON.stringify(lastScenarioResult, null, 2)}
          </pre>
        </div>
      )}

    </div>
  );
}
