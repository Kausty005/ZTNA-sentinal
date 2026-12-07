import React, { createContext, useContext, useState, useEffect, useRef } from 'react';

const ZtnaContext = createContext();

export const ZtnaProvider = ({ children }) => {
  const [connected, setConnected] = useState(false);
  const [stats, setStats] = useState({
    total_requests: 48,
    allowed_requests: 42,
    blocked_attacks: 6,
    active_sessions: 2,
    avg_trust_score: 84.5,
    active_alerts_count: 0,
    quarantined_count: 0
  });
  const [auditLogs, setAuditLogs] = useState([]);
  const [activeSessions, setActiveSessions] = useState([]);
  const [threatAlerts, setThreatAlerts] = useState([]);
  const [trafficFlows, setTrafficFlows] = useState([]);
  const [policies, setPolicies] = useState([]);
  const [quarantined, setQuarantined] = useState({ ips: [], devices: [] });
  const [scenarioRunning, setScenarioRunning] = useState(false);
  const [lastScenarioResult, setLastScenarioResult] = useState(null);
  
  const wsRef = useRef(null);

  // Initial REST fetch fallback
  const fetchAllInitialData = async () => {
    try {
      const statsRes = await fetch('http://localhost:8000/api/telemetry/stats');
      if (statsRes.ok) setStats(await statsRes.json());

      const logsRes = await fetch('http://localhost:8000/api/audit/logs?limit=30');
      if (logsRes.ok) setAuditLogs(await logsRes.json());

      const sessRes = await fetch('http://localhost:8000/api/auth/sessions');
      if (sessRes.ok) setActiveSessions(await sessRes.json());

      const alertsRes = await fetch('http://localhost:8000/api/siem/alerts?limit=20');
      if (alertsRes.ok) setThreatAlerts(await alertsRes.json());

      const flowsRes = await fetch('http://localhost:8000/api/network/flows?limit=30');
      if (flowsRes.ok) setTrafficFlows(await flowsRes.json());

      const polRes = await fetch('http://localhost:8000/api/policies');
      if (polRes.ok) setPolicies(await polRes.json());

      const qRes = await fetch('http://localhost:8000/api/siem/quarantined');
      if (qRes.ok) setQuarantined(await qRes.json());
    } catch (err) {
      console.warn("REST initial load fallback error:", err);
    }
  };

  useEffect(() => {
    fetchAllInitialData();

    // Setup WebSocket
    let reconnectTimeout = null;
    const connectWs = () => {
      try {
        const wsUrl = 'ws://localhost:8000/ws/telemetry';
        const ws = new WebSocket(wsUrl);
        wsRef.current = ws;

        ws.onopen = () => {
          setConnected(true);
          console.log("ZTNA Telemetry WebSocket connected");
        };

        ws.onmessage = (event) => {
          try {
            const msg = JSON.parse(event.data);
            if (msg.type === "INITIAL_SNAPSHOT") {
              setStats(msg.payload.stats || stats);
              if (msg.payload.recent_logs) setAuditLogs(msg.payload.recent_logs);
              if (msg.payload.active_sessions) setActiveSessions(msg.payload.active_sessions);
              if (msg.payload.recent_alerts) setThreatAlerts(msg.payload.recent_alerts);
              if (msg.payload.traffic_flows) setTrafficFlows(msg.payload.traffic_flows);
            } else if (msg.type === "AUDIT_EVENT") {
              setAuditLogs(prev => [msg.payload, ...prev.slice(0, 49)]);
              // update counts
              setStats(prev => ({
                ...prev,
                total_requests: prev.total_requests + 1,
                allowed_requests: msg.payload.decision === "ALLOW" ? prev.allowed_requests + 1 : prev.allowed_requests,
                blocked_attacks: msg.payload.decision !== "ALLOW" ? prev.blocked_attacks + 1 : prev.blocked_attacks
              }));
            } else if (msg.type === "TRAFFIC_FLOW") {
              setTrafficFlows(prev => [msg.payload, ...prev.slice(0, 49)]);
            } else if (msg.type === "THREAT_ALERT") {
              setThreatAlerts(prev => [msg.payload, ...prev]);
              setStats(prev => ({ ...prev, active_alerts_count: prev.active_alerts_count + 1 }));
            } else if (msg.type === "SESSIONS_UPDATED") {
              setActiveSessions(msg.payload);
              setStats(prev => ({ ...prev, active_sessions: msg.payload.length }));
            } else if (msg.type === "POLICIES_UPDATED") {
              setPolicies(msg.payload);
            } else if (msg.type === "SCENARIO_EXECUTED") {
              setLastScenarioResult(msg.payload);
            }
          } catch (e) {
            console.error("Failed to parse WS message", e);
          }
        };

        ws.onclose = () => {
          setConnected(false);
          reconnectTimeout = setTimeout(connectWs, 3000);
        };

        ws.onerror = () => {
          ws.close();
        };
      } catch (err) {
        setConnected(false);
        reconnectTimeout = setTimeout(connectWs, 3000);
      }
    };

    connectWs();

    // Heartbeat polling every 10 seconds for real-time stats update
    const interval = setInterval(fetchAllInitialData, 10000);

    return () => {
      clearInterval(interval);
      if (reconnectTimeout) clearTimeout(reconnectTimeout);
      if (wsRef.current) wsRef.current.close();
    };
  }, []);

  const runScenario = async (scenarioId) => {
    setScenarioRunning(true);
    setLastScenarioResult(null);
    try {
      const res = await fetch(`http://localhost:8000/api/simulator/run/${scenarioId}`, {
        method: 'POST'
      });
      const data = await res.json();
      setLastScenarioResult(data);
      await fetchAllInitialData();
      return data;
    } catch (err) {
      console.error("Scenario execution failed", err);
    } finally {
      setScenarioRunning(false);
    }
  };

  const clearQuarantine = async (entity) => {
    try {
      await fetch(`http://localhost:8000/api/siem/clear-quarantine?entity=${encodeURIComponent(entity)}`, {
        method: 'POST'
      });
      await fetchAllInitialData();
    } catch (err) {
      console.error("Clear quarantine failed", err);
    }
  };

  return (
    <ZtnaContext.Provider
      value={{
        connected,
        stats,
        auditLogs,
        activeSessions,
        threatAlerts,
        trafficFlows,
        policies,
        quarantined,
        scenarioRunning,
        lastScenarioResult,
        runScenario,
        clearQuarantine,
        refreshData: fetchAllInitialData
      }}
    >
      {children}
    </ZtnaContext.Provider>
  );
};

export const useZtna = () => useContext(ZtnaContext);
