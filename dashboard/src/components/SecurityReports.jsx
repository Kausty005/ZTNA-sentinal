import React, { useState, useEffect } from 'react';
import { FileText, Download, Printer, ShieldCheck, CheckCircle2, Award, Zap } from 'lucide-react';
import { useZtna } from '../context/ZtnaContext';

export default function SecurityReports() {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('http://localhost:8000/api/reports/nist')
      .then(res => res.json())
      .then(data => {
        setReport(data);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  const handleDownloadCsv = () => {
    window.open('http://localhost:8000/api/reports/logs/csv', '_blank');
  };

  const handlePrint = () => {
    window.print();
  };

  if (loading) {
    return <div style={{ padding: '40px', textAlign: 'center', color: 'var(--text-muted)' }}>Generating Security Audit Report...</div>;
  }

  return (
    <div style={{ padding: '24px 28px' }}>
      
      {/* Action Header */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '22px' }}>
        <div>
          <h3 style={{ fontSize: '1.15rem', fontWeight: 700, color: '#fff' }}>
            NIST SP 800-207 Zero Trust Security & Performance Audit
          </h3>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            Report ID: <span className="font-mono" style={{ color: 'var(--text-cyan)' }}>{report?.report_id}</span> • Generated: {report?.generated_at}
          </p>
        </div>

        <div style={{ display: 'flex', gap: '10px' }}>
          <button className="btn-secondary" onClick={handleDownloadCsv}>
            <Download size={14} />
            <span>Export CSV Logs</span>
          </button>
          <button className="btn-primary" onClick={handlePrint}>
            <Printer size={14} />
            <span>Print Compliance Report</span>
          </button>
        </div>
      </div>

      {/* Top Compliance Maturity Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '18px', marginBottom: '24px' }}>
        <div className="glass-card" style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ width: '48px', height: '48px', borderRadius: '12px', background: 'rgba(16, 185, 129, 0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#10b981' }}>
            <Award size={26} />
          </div>
          <div>
            <div className="kpi-label">NIST SP 800-207 Score</div>
            <div className="kpi-value" style={{ color: '#34d399' }}>{report?.overall_compliance_percentage}%</div>
            <div className="kpi-subtext" style={{ color: 'var(--text-emerald)' }}>Level 4 Mature Zero Trust</div>
          </div>
        </div>

        <div className="glass-card" style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ width: '48px', height: '48px', borderRadius: '12px', background: 'rgba(6, 182, 212, 0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#06b6d4' }}>
            <Zap size={26} />
          </div>
          <div>
            <div className="kpi-label">PDP Evaluation Latency</div>
            <div className="kpi-value" style={{ color: '#38bdf8' }}>{report?.telemetry_summary?.avg_policy_evaluation_latency_ms} ms</div>
            <div className="kpi-subtext">Sub-2ms continuous decision loop</div>
          </div>
        </div>

        <div className="glass-card" style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ width: '48px', height: '48px', borderRadius: '12px', background: 'rgba(139, 92, 246, 0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#8b5cf6' }}>
            <ShieldCheck size={26} />
          </div>
          <div>
            <div className="kpi-label">Enforced Perimeters</div>
            <div className="kpi-value" style={{ color: '#fff' }}>7 / 7 Tenets</div>
            <div className="kpi-subtext">Zero Trust Tenets Fully Addressed</div>
          </div>
        </div>
      </div>

      {/* NIST SP 800-207 Tenets Checklist Table */}
      <div className="glass-card">
        <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: '#fff', marginBottom: '14px' }}>
          NIST Special Publication 800-207 Tenet Implementation Scorecard
        </h4>

        <div style={{ overflowX: 'auto' }}>
          <table className="ztna-table">
            <thead>
              <tr>
                <th>Tenet #</th>
                <th>Zero Trust Principle</th>
                <th>System Implementation</th>
                <th>Compliance Status</th>
                <th>Maturity Score</th>
              </tr>
            </thead>
            <tbody>
              {report?.nist_tenets?.map(t => (
                <tr key={t.tenet_number}>
                  <td className="font-mono" style={{ fontWeight: 700, color: '#06b6d4' }}>
                    Tenet #{t.tenet_number}
                  </td>
                  <td style={{ fontWeight: 600, color: '#fff' }}>
                    {t.title}
                  </td>
                  <td style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                    {t.implementation}
                  </td>
                  <td>
                    <span className="badge badge-compliant">
                      <CheckCircle2 size={12} /> {t.status}
                    </span>
                  </td>
                  <td>
                    <span style={{ fontWeight: 800, color: '#34d399' }}>
                      {t.score}%
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

    </div>
  );
}
