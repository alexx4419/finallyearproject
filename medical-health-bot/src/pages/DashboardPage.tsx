import { useState, useEffect } from "react";
import { auth } from "../firebase";
import { getProfile, calculateBMI, getDietAdvice, saveHealthRecord } from "../api";

export default function DashboardPage() {
  const [profile, setProfile] = useState<any>(null);
  const [bmiResult, setBmiResult] = useState<any>(null);
  const [dietAdvice, setDietAdvice] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [bmiLoading, setBmiLoading] = useState(false);
  const [dietLoading, setDietLoading] = useState(false);
  const [height, setHeight] = useState("");
  const [weight, setWeight] = useState("");
  const [activeTab, setActiveTab] = useState<"overview" | "bmi" | "diet">("overview");

  const user = auth.currentUser;
  const user_id = user?.uid || "guest";

  useEffect(() => {
    loadProfile();
  }, []);

  const loadProfile = async () => {
    try {
      const token = await user?.getIdToken();
      if (token) {
        const data = await getProfile(user_id, token);
        setProfile(data);
        if (data?.profile?.height_cm) setHeight(String(data.profile.height_cm));
        if (data?.profile?.weight_kg) setWeight(String(data.profile.weight_kg));
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleBMI = async () => {
    if (!height || !weight) return alert("Enter height and weight");
    setBmiLoading(true);
    try {
      const result = await calculateBMI(parseFloat(height), parseFloat(weight));
      setBmiResult(result);
      await saveHealthRecord(user_id, "bmi", { bmi: result.bmi, category: result.category, height, weight });
    } catch (e) {
      console.error(e);
    }
    setBmiLoading(false);
  };

  const handleDiet = async () => {
    setDietLoading(true);
    try {
      const profileData = {
        chronic_conditions: profile?.profile?.chronic_conditions || [],
        bmi_category: bmiResult?.category || "Normal weight"
      };
      const result = await getDietAdvice(profileData);
      setDietAdvice(result);
    } catch (e) {
      console.error(e);
    }
    setDietLoading(false);
  };

  const getBmiColor = (category: string) => {
    const map: any = { "Underweight": "#3b82f6", "Normal weight": "#10b981", "Overweight": "#f59e0b", "Obese": "#ef4444" };
    return map[category] || "#6b7280";
  };

  const getBmiPercent = (bmi: number) => Math.min(Math.max(((bmi - 10) / 30) * 100, 0), 100);

  if (loading) return <div className="page-loading"><div className="spinner"></div><p>Loading dashboard...</p></div>;

  return (
    <div className="page-container">
      <div className="page-header">
        <h1 className="page-title">📊 Health Dashboard</h1>
        <p className="page-subtitle">Your personal health overview</p>
      </div>

      {/* Stats Row */}
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon" style={{ background: "#eff6ff", color: "#3b82f6" }}>👤</div>
          <div className="stat-content">
            <span className="stat-label">Profile</span>
            <span className="stat-value">{profile?.display_name || user?.email?.split("@")[0] || "User"}</span>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon" style={{ background: "#ecfdf5", color: "#10b981" }}>🩺</div>
          <div className="stat-content">
            <span className="stat-label">Blood Type</span>
            <span className="stat-value">{profile?.profile?.blood_type || "—"}</span>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon" style={{ background: "#fef3c7", color: "#d97706" }}>📏</div>
          <div className="stat-content">
            <span className="stat-label">Height</span>
            <span className="stat-value">{profile?.profile?.height_cm ? `${profile.profile.height_cm} cm` : "—"}</span>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon" style={{ background: "#fdf2f8", color: "#9333ea" }}>⚖️</div>
          <div className="stat-content">
            <span className="stat-label">Weight</span>
            <span className="stat-value">{profile?.profile?.weight_kg ? `${profile.profile.weight_kg} kg` : "—"}</span>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="dash-tabs">
        {(["overview", "bmi", "diet"] as const).map(tab => (
          <button key={tab} className={`dash-tab${activeTab === tab ? " active" : ""}`} onClick={() => setActiveTab(tab)}>
            {tab === "overview" ? "📋 Overview" : tab === "bmi" ? "⚖️ BMI Calculator" : "🥗 Diet & Nutrition"}
          </button>
        ))}
      </div>

      {/* Overview Tab */}
      {activeTab === "overview" && (
        <div className="dash-content">
          <div className="quick-actions-section">
            <h3>Quick Actions</h3>
            <div className="quick-actions-grid">
              {[
                { emoji: "💬", label: "Start Chat", path: "/chat", color: "#eff6ff", border: "#bfdbfe" },
                { emoji: "📋", label: "Health Records", path: "/records", color: "#ecfdf5", border: "#a7f3d0" },
                { emoji: "👤", label: "Edit Profile", path: "/profile", color: "#fdf4ff", border: "#e9d5ff" },
                { emoji: "🛡️", label: "Admin Panel", path: "/admin", color: "#fff7ed", border: "#fed7aa" },
              ].map(action => (
                <a key={action.path} href={action.path} className="quick-action-card" style={{ background: action.color, borderColor: action.border }}>
                  <span className="qa-emoji">{action.emoji}</span>
                  <span className="qa-label">{action.label}</span>
                </a>
              ))}
            </div>
          </div>

          {/* Conditions & Allergies */}
          {profile?.profile && (
            <div className="info-cards-row">
              <div className="info-card">
                <h4>🦠 Chronic Conditions</h4>
                {profile.profile.chronic_conditions?.length > 0
                  ? profile.profile.chronic_conditions.map((c: string, i: number) => (
                    <span key={i} className="tag tag-danger">{c}</span>
                  ))
                  : <span className="tag tag-success">No conditions recorded</span>
                }
              </div>
              <div className="info-card">
                <h4>⚠️ Allergies</h4>
                {profile.profile.allergies?.length > 0
                  ? profile.profile.allergies.map((a: string, i: number) => (
                    <span key={i} className="tag tag-warning">{a}</span>
                  ))
                  : <span className="tag tag-success">No allergies recorded</span>
                }
              </div>
            </div>
          )}

          {/* Emergency Helplines */}
          <div className="emergency-section">
            <h3>🆘 Emergency Helplines</h3>
            <div className="helplines-grid">
              {[
                { name: "National Emergency", number: "112", color: "#ef4444" },
                { name: "Ambulance", number: "102", color: "#f59e0b" },
                { name: "AIIMS Emergency", number: "011-26588500", color: "#3b82f6" },
                { name: "iCall (Mental Health)", number: "9152987821", color: "#8b5cf6" },
                { name: "Vandrevala Foundation", number: "1860-2662-345", color: "#10b981" },
                { name: "Women Helpline", number: "1091", color: "#ec4899" },
              ].map((h, i) => (
                <a key={i} href={`tel:${h.number}`} className="helpline-card" style={{ borderLeft: `4px solid ${h.color}` }}>
                  <span className="helpline-name">{h.name}</span>
                  <span className="helpline-number" style={{ color: h.color }}>{h.number}</span>
                </a>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* BMI Tab */}
      {activeTab === "bmi" && (
        <div className="dash-content">
          <div className="bmi-card">
            <h3>⚖️ BMI Calculator</h3>
            <p className="bmi-desc">Body Mass Index (BMI) is a measure of body fat based on height and weight.</p>
            <div className="bmi-inputs">
              <div className="input-group">
                <label>Height (cm)</label>
                <input type="number" placeholder="e.g. 170" value={height} onChange={e => setHeight(e.target.value)} className="dash-input" />
              </div>
              <div className="input-group">
                <label>Weight (kg)</label>
                <input type="number" placeholder="e.g. 65" value={weight} onChange={e => setWeight(e.target.value)} className="dash-input" />
              </div>
            </div>
            <button className="btn-primary" onClick={handleBMI} disabled={bmiLoading}>
              {bmiLoading ? "Calculating..." : "Calculate BMI"}
            </button>

            {bmiResult && !bmiResult.error && (
              <div className="bmi-result">
                <div className="bmi-gauge-container">
                  <div className="bmi-gauge-bar">
                    <div className="bmi-gauge-track">
                      <div className="bmi-gauge-fill" style={{ width: `${getBmiPercent(bmiResult.bmi)}%`, background: getBmiColor(bmiResult.category) }}></div>
                      <div className="bmi-gauge-marker" style={{ left: `${getBmiPercent(bmiResult.bmi)}%` }}></div>
                    </div>
                    <div className="bmi-gauge-labels">
                      <span>Underweight</span><span>Normal</span><span>Overweight</span><span>Obese</span>
                    </div>
                  </div>
                </div>
                <div className="bmi-score" style={{ color: getBmiColor(bmiResult.category) }}>
                  <span className="bmi-number">{bmiResult.bmi}</span>
                  <span className="bmi-category">{bmiResult.category}</span>
                </div>
                <p className="bmi-advice">{bmiResult.advice}</p>
                <div className="bmi-healthy-range">
                  <span>Healthy weight range for your height: <strong>{bmiResult.healthy_weight_range?.min} — {bmiResult.healthy_weight_range?.max} kg</strong></span>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Diet Tab */}
      {activeTab === "diet" && (
        <div className="dash-content">
          <div className="diet-card">
            <h3>🥗 Personalized Diet & Nutrition</h3>
            <p>Get a diet plan tailored to your health profile and conditions.</p>
            <button className="btn-primary" onClick={handleDiet} disabled={dietLoading}>
              {dietLoading ? "Generating..." : "Get My Diet Plan"}
            </button>

            {dietAdvice && (
              <div className="diet-result">
                <div className="diet-plan-header">
                  <h4>{dietAdvice.diet_plan?.name}</h4>
                  <span className="tag tag-success">🎯 {dietAdvice.calories_target}</span>
                </div>

                <div className="diet-sections-grid">
                  <div className="diet-section eat">
                    <h5>✅ Foods to Eat</h5>
                    <ul>{dietAdvice.diet_plan?.foods_to_eat?.map((f: string, i: number) => <li key={i}>{f}</li>)}</ul>
                  </div>
                  <div className="diet-section avoid">
                    <h5>❌ Foods to Avoid</h5>
                    <ul>{dietAdvice.diet_plan?.foods_to_avoid?.map((f: string, i: number) => <li key={i}>{f}</li>)}</ul>
                  </div>
                </div>

                <div className="meal-plan">
                  <h5>📅 Sample Meal Plan</h5>
                  {dietAdvice.meal_plan && Object.entries(dietAdvice.meal_plan).map(([meal, desc]: [string, any]) => (
                    <div key={meal} className="meal-row">
                      <span className="meal-name">{meal.replace("_", " ").toUpperCase()}</span>
                      <span className="meal-desc">{desc}</span>
                    </div>
                  ))}
                </div>

                <div className="diet-tips">
                  <h5>💡 Key Tips</h5>
                  {dietAdvice.diet_plan?.tips?.map((tip: string, i: number) => (
                    <div key={i} className="tip-item">• {tip}</div>
                  ))}
                  <div className="tip-item">💧 {dietAdvice.water_intake}</div>
                  <div className="tip-item">🏃 {dietAdvice.exercise_recommendation}</div>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
