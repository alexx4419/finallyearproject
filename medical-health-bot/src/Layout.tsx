import { Link, useLocation } from "react-router-dom";
import { logoutUser } from "./auth";

const NAV_ITEMS = [
  { path: "/chat", emoji: "🏥", label: "Medical Chat" },
  { path: "/dashboard", emoji: "�", label: "Health Dashboard" },
  { path: "/records", emoji: "�️", label: "Medical Records" },
  { path: "/profile", emoji: "�‍⚕️", label: "Health Profile" },
  { path: "/admin", emoji: "⚕️", label: "Admin Panel" },
];

export default function Layout({ children }: { children: React.ReactNode }) {
  const location = useLocation();

  return (
    <div className="app-layout">
      <nav className="app-nav">
        <div className="nav-logo" title="MedHealth AI">
          <span>⚕️</span>
        </div>

        <div className="nav-links">
          {NAV_ITEMS.map((item) => (
            <Link
              key={item.path}
              to={item.path}
              className={`nav-item${location.pathname === item.path ? " active" : ""}`}
              title={item.label}
            >
              <span className="nav-icon">{item.emoji}</span>
              <span className="nav-label">{item.label}</span>
            </Link>
          ))}
        </div>

        <button onClick={logoutUser} className="nav-item nav-logout" title="Logout">
          <span className="nav-icon">🚪</span>
          <span className="nav-label">Logout</span>
        </button>
      </nav>

      <main className="app-main">
        {children}
      </main>
    </div>
  );
}
