import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { useEffect, useState } from "react";
import { auth } from "./firebase";
import LoginPage from "./LoginPage";
import ChatPage from "./ChatPage";
import ProfilePage from "./ProfilePage";
import DashboardPage from "./pages/DashboardPage";
import AdminPage from "./pages/AdminPage";
import HealthRecordsPage from "./pages/HealthRecordsPage";
import Layout from "./Layout";

function App() {
  const [user, setUser] = useState<any>(null);
  const [checking, setChecking] = useState(true);

  useEffect(() => {
    const unsub = auth.onAuthStateChanged((u) => {
      setUser(u);
      setChecking(false);
    });
    return () => unsub();
  }, []);

  if (checking) {
    return (
      <div style={{ display: "flex", alignItems: "center", justifyContent: "center", height: "100vh", background: "#f8fafc" }}>
        <div style={{ textAlign: "center" }}>
          <div style={{ fontSize: 40, marginBottom: 16 }}>✚</div>
          <p style={{ color: "#64748b" }}>Loading MedBot...</p>
        </div>
      </div>
    );
  }

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={user ? <Navigate to="/chat" /> : <LoginPage />} />
        <Route path="/chat" element={user ? <Layout><ChatPage /></Layout> : <Navigate to="/" />} />
        <Route path="/dashboard" element={user ? <Layout><DashboardPage /></Layout> : <Navigate to="/" />} />
        <Route path="/records" element={user ? <Layout><HealthRecordsPage /></Layout> : <Navigate to="/" />} />
        <Route path="/profile" element={user ? <Layout><ProfilePage /></Layout> : <Navigate to="/" />} />
        <Route path="/admin" element={user ? <Layout><AdminPage /></Layout> : <Navigate to="/" />} />
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;