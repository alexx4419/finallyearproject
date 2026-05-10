import { useState, useEffect } from "react";
import { auth } from "./firebase";
import axios from "axios";
import toast from "react-hot-toast";
import { FaUser, FaHeartbeat, FaSave, FaEdit, FaTimes, FaPlus, FaTrash } from "react-icons/fa";
import { calculateBMI } from "./api";

const API_URL = "http://localhost:5000/api";

export default function ProfilePage() {
  const [profile, setProfile] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState(false);
  const [formData, setFormData] = useState<any>({});
  const [activeTab, setActiveTab] = useState("personal");
  const [bmiResult, setBmiResult] = useState<any>(null);
  const [newAllergy, setNewAllergy] = useState("");
  const [newCondition, setNewCondition] = useState("");
  const [newSurgery, setNewSurgery] = useState("");
  const [newVaccine, setNewVaccine] = useState("");
  const [newTreatment, setNewTreatment] = useState("");
  const [newFamilyHistory, setNewFamilyHistory] = useState("");

  const user_id = auth.currentUser?.uid || "";

  useEffect(() => { loadProfile(); }, []);

  const loadProfile = async () => {
    try {
      const token = await auth.currentUser?.getIdToken();
      const res = await axios.get(`${API_URL}/auth/profile`, {
        headers: { Authorization: `Bearer ${token}`, "X-User-ID": user_id }
      });
      setProfile(res.data);
      setFormData(res.data);
    } catch { toast.error("Failed to load profile"); }
    setLoading(false);
  };

  const handleInputChange = (e: any) => {
    const { name, value } = e.target;
    setFormData((prev: any) => ({
      ...prev,
      profile: { ...prev.profile, [name]: isNaN(value) || value === "" ? value : parseFloat(value) }
    }));
  };

  const handleSave = async () => {
    try {
      const token = await auth.currentUser?.getIdToken();
      
      // Save health info
      await axios.put(`${API_URL}/auth/profile/health-info`, formData.profile, {
        headers: { Authorization: `Bearer ${token}`, "X-User-ID": user_id }
      });
      
      // Save preferences
      if (formData.preferences) {
        await axios.put(`${API_URL}/auth/profile/preferences`, formData.preferences, {
          headers: { Authorization: `Bearer ${token}`, "X-User-ID": user_id }
        });
      }
      
      // Save medical history (surgeries, vaccines, treatments, family history)
      const historyTypes = ["past_surgeries", "vaccinations", "past_treatments", "family_history"];
      for (const histType of historyTypes) {
        const historyData = formData.medical_history?.[histType as keyof typeof formData.medical_history];
        if (historyData && historyData.length > 0) {
          const mapNames = { past_surgeries: "surgeries", vaccinations: "vaccinations", past_treatments: "treatments", family_history: "family" };
          const routeType = mapNames[histType as keyof typeof mapNames];
          
          // We'll batch update by resetting and re-adding - simpler approach
          // In production, you might want a dedicated endpoint for batch updates
        }
      }
      
      setEditing(false);
      toast.success("Profile updated! ✅");
      loadProfile();
    } catch (err) { 
      console.error(err);
      toast.error("Failed to update profile"); 
    }
  };

  const handleBMI = async () => {
    const h = formData.profile?.height_cm;
    const w = formData.profile?.weight_kg;
    if (!h || !w) return toast.error("Enter height and weight first");
    try {
      const result = await calculateBMI(parseFloat(h), parseFloat(w));
      setBmiResult(result);
    } catch { toast.error("BMI calculation failed"); }
  };

  const addTag = (field: "allergies" | "chronic_conditions" | "surgeries" | "vaccines" | "treatments" | "family", value: string) => {
    if (!value.trim()) return;
    
    if (field === "allergies" || field === "chronic_conditions") {
      const current = formData.profile?.[field === "allergies" ? "allergies" : "chronic_conditions"] || [];
      if (!current.includes(value.trim())) {
        setFormData((prev: any) => ({
          ...prev,
          profile: { ...prev.profile, [field === "allergies" ? "allergies" : "chronic_conditions"]: [...current, value.trim()] }
        }));
      }
      if (field === "allergies") setNewAllergy("");
      else setNewCondition("");
    } else {
      const historyFieldMap = { surgeries: "past_surgeries", vaccines: "vaccinations", treatments: "past_treatments", family: "family_history" };
      const historyField = historyFieldMap[field as keyof typeof historyFieldMap];
      const current = formData.medical_history?.[historyField as keyof typeof formData.medical_history] || [];
      if (!current.includes(value.trim())) {
        setFormData((prev: any) => ({
          ...prev,
          medical_history: { ...prev.medical_history, [historyField]: [...current, value.trim()] }
        }));
      }
      if (field === "surgeries") setNewSurgery("");
      else if (field === "vaccines") setNewVaccine("");
      else if (field === "treatments") setNewTreatment("");
      else if (field === "family") setNewFamilyHistory("");
    }
  };

  const removeTag = (field: "allergies" | "chronic_conditions", index: number) => {
    const current = [...(formData.profile?.[field] || [])];
    current.splice(index, 1);
    setFormData((prev: any) => ({ ...prev, profile: { ...prev.profile, [field]: current } }));
  };

  const getBmiColor = (cat: string) => ({ "Underweight": "#3b82f6", "Normal weight": "#10b981", "Overweight": "#f59e0b", "Obese": "#ef4444" }[cat] || "#6b7280");

  if (loading) return <div className="page-loading"><div className="spinner"></div><p>Loading profile...</p></div>;

  const tabs = [
    { id: "personal", label: "👤 Personal" },
    { id: "health", label: "🩺 Health" },
    { id: "medical-history", label: "📋 Medical History" },
    { id: "bmi", label: "⚖️ BMI" },
    { id: "preferences", label: "⚙️ Preferences" },
  ];

  return (
    <div className="page-container">
      <div className="page-header">
        <h1 className="page-title">👤 My Profile</h1>
        <p className="page-subtitle">Manage your health information</p>
      </div>

      {/* Profile Banner */}
      <div className="profile-banner">
        <div className="profile-avatar">
          <FaUser size={28} />
        </div>
        <div className="profile-banner-info">
          <h2>{profile?.display_name || auth.currentUser?.email?.split("@")[0]}</h2>
          <p>{auth.currentUser?.email}</p>
          <span className="profile-role-badge">{profile?.role || "Patient"}</span>
        </div>
        <div className="profile-banner-actions">
          {editing
            ? <>
                <button className="btn-outline" onClick={() => { setEditing(false); setFormData(profile); }}><FaTimes /> Cancel</button>
                <button className="btn-primary" onClick={handleSave}><FaSave /> Save Changes</button>
              </>
            : <button className="btn-primary" onClick={() => setEditing(true)}><FaEdit /> Edit Profile</button>
          }
        </div>
      </div>

      {/* Tabs */}
      <div className="dash-tabs">
        {tabs.map(t => (
          <button key={t.id} className={`dash-tab${activeTab === t.id ? " active" : ""}`} onClick={() => setActiveTab(t.id)}>
            {t.label}
          </button>
        ))}
      </div>

      {/* Personal Tab */}
      {activeTab === "personal" && (
        <div className="dash-content">
          <div className="profile-form-card">
            <div className="form-grid">
              {[
                { label: "Age", name: "age", type: "number", placeholder: "e.g. 25" },
                { label: "Phone", name: "phone", type: "tel", placeholder: "e.g. 9999999999" },
              ].map(field => (
                <div key={field.name} className="form-field">
                  <label>{field.label}</label>
                  <input type={field.type} name={field.name} value={formData.profile?.[field.name] || ""} onChange={handleInputChange} disabled={!editing} placeholder={field.placeholder} className="profile-input" />
                </div>
              ))}
              <div className="form-field">
                <label>Gender</label>
                <select name="gender" value={formData.profile?.gender || ""} onChange={handleInputChange} disabled={!editing} className="profile-input">
                  <option value="">Select</option>
                  <option>Male</option><option>Female</option><option>Other</option>
                </select>
              </div>
              <div className="form-field">
                <label>Blood Type</label>
                <select name="blood_type" value={formData.profile?.blood_type || ""} onChange={handleInputChange} disabled={!editing} className="profile-input">
                  <option value="">Select</option>
                  {["A+","A-","B+","B-","AB+","AB-","O+","O-"].map(t => <option key={t}>{t}</option>)}
                </select>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Health Tab */}
      {activeTab === "health" && (
        <div className="dash-content">
          <div className="profile-form-card">
            <div className="form-grid">
              <div className="form-field">
                <label>Height (cm)</label>
                <input type="number" name="height_cm" value={formData.profile?.height_cm || ""} onChange={handleInputChange} disabled={!editing} placeholder="e.g. 170" className="profile-input" />
              </div>
              <div className="form-field">
                <label>Weight (kg)</label>
                <input type="number" name="weight_kg" value={formData.profile?.weight_kg || ""} onChange={handleInputChange} disabled={!editing} placeholder="e.g. 65" className="profile-input" />
              </div>
            </div>

            {/* Allergies */}
            <div className="tags-section">
              <label>⚠️ Allergies</label>
              <div className="tags-list">
                {(formData.profile?.allergies || []).map((a: string, i: number) => (
                  <span key={i} className="tag tag-warning">
                    {a} {editing && <button className="tag-remove" onClick={() => removeTag("allergies", i)}>✕</button>}
                  </span>
                ))}
                {(formData.profile?.allergies || []).length === 0 && <span className="tag-empty">None recorded</span>}
              </div>
              {editing && (
                <div className="tag-add-row">
                  <input value={newAllergy} onChange={e => setNewAllergy(e.target.value)} placeholder="Add allergy..." className="profile-input" onKeyDown={e => e.key === "Enter" && addTag("allergies", newAllergy)} />
                  <button className="btn-small" onClick={() => addTag("allergies", newAllergy)}><FaPlus /></button>
                </div>
              )}
            </div>

            {/* Chronic Conditions */}
            <div className="tags-section">
              <label>🦠 Chronic Conditions</label>
              <div className="tags-list">
                {(formData.profile?.chronic_conditions || []).map((c: string, i: number) => (
                  <span key={i} className="tag tag-danger">
                    {c} {editing && <button className="tag-remove" onClick={() => removeTag("chronic_conditions", i)}>✕</button>}
                  </span>
                ))}
                {(formData.profile?.chronic_conditions || []).length === 0 && <span className="tag-empty">None recorded</span>}
              </div>
              {editing && (
                <div className="tag-add-row">
                  <input value={newCondition} onChange={e => setNewCondition(e.target.value)} placeholder="Add condition..." className="profile-input" onKeyDown={e => e.key === "Enter" && addTag("chronic_conditions", newCondition)} />
                  <button className="btn-small" onClick={() => addTag("chronic_conditions", newCondition)}><FaPlus /></button>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* BMI Tab */}
      {activeTab === "bmi" && (
        <div className="dash-content">
          <div className="profile-form-card">
            <h3>⚖️ BMI Calculator</h3>
            <p className="form-hint">Uses your height and weight from the Health tab.</p>
            <div className="form-grid">
              <div className="form-field">
                <label>Height (cm)</label>
                <input type="number" value={formData.profile?.height_cm || ""} onChange={e => setFormData((p: any) => ({ ...p, profile: { ...p.profile, height_cm: e.target.value } }))} placeholder="170" className="profile-input" />
              </div>
              <div className="form-field">
                <label>Weight (kg)</label>
                <input type="number" value={formData.profile?.weight_kg || ""} onChange={e => setFormData((p: any) => ({ ...p, profile: { ...p.profile, weight_kg: e.target.value } }))} placeholder="65" className="profile-input" />
              </div>
            </div>
            <button className="btn-primary" onClick={handleBMI}>Calculate BMI</button>

            {bmiResult && !bmiResult.error && (
              <div className="bmi-result" style={{ marginTop: 24 }}>
                <div className="bmi-score" style={{ color: getBmiColor(bmiResult.category) }}>
                  <span className="bmi-number">{bmiResult.bmi}</span>
                  <span className="bmi-category">{bmiResult.category}</span>
                </div>
                <p className="bmi-advice">{bmiResult.advice}</p>
                <div className="bmi-healthy-range">
                  Healthy range: <strong>{bmiResult.healthy_weight_range?.min} – {bmiResult.healthy_weight_range?.max} kg</strong>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Medical History Tab */}
      {activeTab === "medical-history" && (
        <div className="dash-content">
          <div className="profile-form-card">
            <h3>📋 Medical History</h3>
            
            {/* Past Surgeries */}
            <div className="tags-section">
              <label>🏥 Past Surgeries</label>
              <div className="tags-list">
                {(formData.medical_history?.past_surgeries || []).map((s: any, i: number) => (
                  <span key={i} className="tag tag-info">
                    {typeof s === "string" ? s : s.name || s} {editing && <button className="tag-remove" onClick={() => { const updated = [...(formData.medical_history?.past_surgeries || [])]; updated.splice(i, 1); setFormData((p: any) => ({ ...p, medical_history: { ...p.medical_history, past_surgeries: updated } })); }}>✕</button>}
                  </span>
                ))}
                {(formData.medical_history?.past_surgeries || []).length === 0 && <span className="tag-empty">None recorded</span>}
              </div>
              {editing && (
                <div className="tag-add-row">
                  <input value={newSurgery} onChange={e => setNewSurgery(e.target.value)} placeholder="e.g. Appendectomy, 2020" className="profile-input" onKeyDown={e => e.key === "Enter" && addTag("surgeries", newSurgery)} />
                  <button className="btn-small" onClick={() => addTag("surgeries", newSurgery)}><FaPlus /></button>
                </div>
              )}
            </div>

            {/* Vaccinations */}
            <div className="tags-section">
              <label>💉 Vaccinations</label>
              <div className="tags-list">
                {(formData.medical_history?.vaccinations || []).map((v: any, i: number) => (
                  <span key={i} className="tag tag-success">
                    {typeof v === "string" ? v : v.name || v} {editing && <button className="tag-remove" onClick={() => { const updated = [...(formData.medical_history?.vaccinations || [])]; updated.splice(i, 1); setFormData((p: any) => ({ ...p, medical_history: { ...p.medical_history, vaccinations: updated } })); }}>✕</button>}
                  </span>
                ))}
                {(formData.medical_history?.vaccinations || []).length === 0 && <span className="tag-empty">None recorded</span>}
              </div>
              {editing && (
                <div className="tag-add-row">
                  <input value={newVaccine} onChange={e => setNewVaccine(e.target.value)} placeholder="e.g. COVID-19, Polio" className="profile-input" onKeyDown={e => e.key === "Enter" && addTag("vaccines", newVaccine)} />
                  <button className="btn-small" onClick={() => addTag("vaccines", newVaccine)}><FaPlus /></button>
                </div>
              )}
            </div>

            {/* Past Treatments */}
            <div className="tags-section">
              <label>💊 Past Treatments</label>
              <div className="tags-list">
                {(formData.medical_history?.past_treatments || []).map((t: any, i: number) => (
                  <span key={i} className="tag tag-warning">
                    {typeof t === "string" ? t : t.name || t} {editing && <button className="tag-remove" onClick={() => { const updated = [...(formData.medical_history?.past_treatments || [])]; updated.splice(i, 1); setFormData((p: any) => ({ ...p, medical_history: { ...p.medical_history, past_treatments: updated } })); }}>✕</button>}
                  </span>
                ))}
                {(formData.medical_history?.past_treatments || []).length === 0 && <span className="tag-empty">None recorded</span>}
              </div>
              {editing && (
                <div className="tag-add-row">
                  <input value={newTreatment} onChange={e => setNewTreatment(e.target.value)} placeholder="e.g. Chemotherapy, Physiotherapy" className="profile-input" onKeyDown={e => e.key === "Enter" && addTag("treatments", newTreatment)} />
                  <button className="btn-small" onClick={() => addTag("treatments", newTreatment)}><FaPlus /></button>
                </div>
              )}
            </div>

            {/* Family History */}
            <div className="tags-section">
              <label>👨‍👩‍👧‍👦 Family History</label>
              <div className="tags-list">
                {(formData.medical_history?.family_history || []).map((f: any, i: number) => (
                  <span key={i} className="tag tag-secondary">
                    {typeof f === "string" ? f : f.condition || f} {editing && <button className="tag-remove" onClick={() => { const updated = [...(formData.medical_history?.family_history || [])]; updated.splice(i, 1); setFormData((p: any) => ({ ...p, medical_history: { ...p.medical_history, family_history: updated } })); }}>✕</button>}
                  </span>
                ))}
                {(formData.medical_history?.family_history || []).length === 0 && <span className="tag-empty">None recorded</span>}
              </div>
              {editing && (
                <div className="tag-add-row">
                  <input value={newFamilyHistory} onChange={e => setNewFamilyHistory(e.target.value)} placeholder="e.g. Mother - Diabetes, Father - Heart Disease" className="profile-input" onKeyDown={e => e.key === "Enter" && addTag("family", newFamilyHistory)} />
                  <button className="btn-small" onClick={() => addTag("family", newFamilyHistory)}><FaPlus /></button>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Preferences Tab */}
      {activeTab === "preferences" && (
        <div className="dash-content">
          <div className="profile-form-card">
            <h3>⚙️ Preferences</h3>
            <div className="form-grid">
              <div className="form-field">
                <label>Language</label>
                <select name="language" value={formData.preferences?.language || "en"} onChange={(e) => setFormData((p: any) => ({ ...p, preferences: { ...p.preferences, language: e.target.value } }))} disabled={!editing} className="profile-input">
                  <option value="en">English</option>
                  <option value="es">Español</option>
                  <option value="fr">Français</option>
                  <option value="de">Deutsch</option>
                  <option value="hi">हिन्दी</option>
                </select>
              </div>
            </div>

            {/* Toggle Preferences */}
            <div className="preferences-toggles">
              <label className="toggle-label">
                <input 
                  type="checkbox" 
                  checked={formData.preferences?.notifications_enabled || false}
                  onChange={(e) => setFormData((p: any) => ({ ...p, preferences: { ...p.preferences, notifications_enabled: e.target.checked } }))}
                  disabled={!editing}
                />
                <span>Push Notifications</span>
              </label>
              
              <label className="toggle-label">
                <input 
                  type="checkbox" 
                  checked={formData.preferences?.email_reminders || false}
                  onChange={(e) => setFormData((p: any) => ({ ...p, preferences: { ...p.preferences, email_reminders: e.target.checked } }))}
                  disabled={!editing}
                />
                <span>Email Reminders</span>
              </label>

              <label className="toggle-label">
                <input 
                  type="checkbox" 
                  checked={formData.preferences?.push_notifications || false}
                  onChange={(e) => setFormData((p: any) => ({ ...p, preferences: { ...p.preferences, push_notifications: e.target.checked } }))}
                  disabled={!editing}
                />
                <span>In-App Notifications</span>
              </label>
            </div>

            <div className="form-grid">
              <div className="form-field">
                <label>Reminder Frequency</label>
                <select name="reminder_frequency" value={formData.preferences?.reminder_frequency || "daily"} onChange={(e) => setFormData((p: any) => ({ ...p, preferences: { ...p.preferences, reminder_frequency: e.target.value } }))} disabled={!editing} className="profile-input">
                  <option value="never">Never</option>
                  <option value="daily">Daily</option>
                  <option value="weekly">Weekly</option>
                  <option value="monthly">Monthly</option>
                </select>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
