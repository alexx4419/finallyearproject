import { useState, useEffect } from "react";
import { getAdminStats, getAdminUsers, getAdminAnalytics, getAdminFeedback } from "../api";

export default function AdminPage() {
  const [stats, setStats] = useState<any>(null);
  const [users, setUsers] = useState<any[]>([]);
  const [analytics, setAnalytics] = useState<any>(null);
  const [feedback, setFeedback] = useState<any[]>([]);
  const [activeTab, setActiveTab] = useState<"overview" | "users" | "feedback">("overview");
  const [loading, setLoading] = useState(true);

  const MODE_LABELS: any = {
    general: "General", symptom_checker: "Symptoms",
    medicine: "Medicine", first_aid: "First Aid", mental_health: "Mental Health"
  };

  useEffect(() => {
    Promise.all([getAdminStats(), getAdminUsers(), getAdminAnalytics(), getAdminFeedback()])
      .then(([s, u, a, f]) => {
        setStats(s); setUsers(u.users || []);
        setAnalytics(a); setFeedback(f.feedback || []);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="page-loading"><div className="spinner"></div><p>Loading...</p></div>;

  return (
    <div className="page-container">
      <div className="page-header">
        <h1 className="page-title">🛡️ Admin Panel</h1>
        <p className="page-subtitle">System analytics and management</p>
      </div>

      <div className="stats-grid">
        {[
          { icon: "👥", label: "Total Users", val: stats?.total_users ?? 0, bg: "#eff6ff", color: "#3b82f6" },
          { icon: "💬", label: "Total Messages", val: stats?.total_messages ?? 0, bg: "#ecfdf5", color: "#10b981" },
          { icon: "👍", label: "Helpful Ratings", val: stats?.helpful_count ?? 0, bg: "#fef3c7", color: "#d97706" },
          { icon: "📈", label: "Helpfulness Rate", val: `${stats?.helpfulness_rate ?? 0}%`, bg: "#f0fdf4", color: "#16a34a" },
        ].map((s, i) => (
          <div key={i} className="stat-card">
            <div className="stat-icon" style={{ background: s.bg, color: s.color }}>{s.icon}</div>
            <div className="stat-content">
              <span className="stat-label">{s.label}</span>
              <span className="stat-value">{s.val}</span>
            </div>
          </div>
        ))}
      </div>

      <div className="dash-tabs">
        {(["overview", "users", "feedback"] as const).map(tab => (
          <button key={tab} className={`dash-tab${activeTab === tab ? " active" : ""}`} onClick={() => setActiveTab(tab)}>
            {tab === "overview" ? "📊 Analytics" : tab === "users" ? "👥 Users" : "💬 Feedback"}
          </button>
        ))}
      </div>

      {activeTab === "overview" && (
        <div className="dash-content">
          <div className="admin-card">
            <h3>Mode Usage</h3>
            {Object.entries(analytics?.mode_counts || {}).length === 0
              ? <p className="empty-state">No data yet.</p>
              : Object.entries(analytics.mode_counts).map(([mode, count]: [string, any]) => {
                const total = Object.values(analytics.mode_counts).reduce((a: any, b: any) => a + b, 0) as number;
                const pct = total > 0 ? Math.round((count / total) * 100) : 0;
                return (
                  <div key={mode} className="mode-bar-row">
                    <span className="mode-bar-label">{MODE_LABELS[mode] || mode}</span>
                    <div className="mode-bar-track"><div className="mode-bar-fill" style={{ width: `${pct}%` }}></div></div>
                    <span className="mode-bar-count">{count} ({pct}%)</span>
                  </div>
                );
              })
            }
          </div>

          <div className="admin-card">
            <h3>Feedback by Mode</h3>
            <div className="feedback-mode-table">
              <div className="table-header"><span>Mode</span><span>👍</span><span>👎</span><span>Score</span></div>
              {Object.entries(analytics?.mode_ratings || {}).map(([mode, data]: [string, any]) => {
                const total = data.helpful + data.unhelpful;
                const score = total > 0 ? Math.round((data.helpful / total) * 100) : 0;
                return (
                  <div key={mode} className="table-row">
                    <span>{MODE_LABELS[mode] || mode}</span>
                    <span className="text-green">{data.helpful}</span>
                    <span className="text-red">{data.unhelpful}</span>
                    <span><span className={`score-badge ${score >= 70 ? "good" : score >= 40 ? "mid" : "bad"}`}>{score}%</span></span>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {activeTab === "users" && (
        <div className="dash-content">
          <div className="admin-card">
            <h3>Active Users ({users.length})</h3>
            {users.length === 0
              ? <p className="empty-state">No users yet.</p>
              : <div className="users-table">
                <div className="table-header"><span>User ID</span><span>Messages</span><span>Last Active</span></div>
                {users.map((u, i) => (
                  <div key={i} className="table-row">
                    <span className="user-id-cell">{u.user_id?.slice(0, 16)}...</span>
                    <span><strong>{u.message_count}</strong></span>
                    <span className="text-muted">{u.last_active?.slice(0, 10) || "—"}</span>
                  </div>
                ))}
              </div>
            }
          </div>
        </div>
      )}

      {activeTab === "feedback" && (
        <div className="dash-content">
          <div className="admin-card">
            <h3>Recent Feedback ({feedback.length})</h3>
            {feedback.length === 0
              ? <p className="empty-state">No feedback yet.</p>
              : feedback.slice().reverse().map((f, i) => (
                <div key={i} className="feedback-item">
                  <div className="feedback-top">
                    <span className={`rating-badge ${f.rating === 1 ? "helpful" : "unhelpful"}`}>
                      {f.rating === 1 ? "👍 Helpful" : "👎 Not Helpful"}
                    </span>
                    <span className="feedback-mode">{MODE_LABELS[f.mode] || f.mode}</span>
                    <span className="text-muted">{f.timestamp?.slice(0, 10)}</span>
                  </div>
                </div>
              ))
            }
          </div>
        </div>
      )}
    </div>
  );
}
