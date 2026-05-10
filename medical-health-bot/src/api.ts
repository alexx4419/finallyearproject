const BASE_URL = "http://localhost:5000/api";

// ============ Auth ============
export const verifyToken = async (token: string) => {
  const res = await fetch(`${BASE_URL}/auth/verify-token`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ token })
  });
  return res.json();
};

// ============ Profile ============
export const getProfile = async (uid: string, token: string) => {
  const res = await fetch(`${BASE_URL}/auth/profile`, {
    headers: { "Authorization": `Bearer ${token}`, "X-User-ID": uid }
  });
  return res.json();
};

export const updateProfile = async (uid: string, token: string, data: any) => {
  const res = await fetch(`${BASE_URL}/auth/profile`, {
    method: "PUT",
    headers: { "Content-Type": "application/json", "Authorization": `Bearer ${token}`, "X-User-ID": uid },
    body: JSON.stringify(data)
  });
  return res.json();
};

export const updateHealthInfo = async (uid: string, token: string, data: any) => {
  const res = await fetch(`${BASE_URL}/auth/profile/health-info`, {
    method: "PUT",
    headers: { "Content-Type": "application/json", "Authorization": `Bearer ${token}`, "X-User-ID": uid },
    body: JSON.stringify(data)
  });
  return res.json();
};

export const updateHealthMetrics = async (uid: string, token: string, data: any) => {
  const res = await fetch(`${BASE_URL}/auth/health-metrics`, {
    method: "PUT",
    headers: { "Content-Type": "application/json", "Authorization": `Bearer ${token}`, "X-User-ID": uid },
    body: JSON.stringify(data)
  });
  return res.json();
};

export const addMedication = async (uid: string, token: string, data: any) => {
  const res = await fetch(`${BASE_URL}/auth/medications`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "Authorization": `Bearer ${token}`, "X-User-ID": uid },
    body: JSON.stringify(data)
  });
  return res.json();
};

export const removeMedication = async (uid: string, token: string, medicineName: string) => {
  const res = await fetch(`${BASE_URL}/auth/medications/${medicineName}`, {
    method: "DELETE",
    headers: { "Authorization": `Bearer ${token}`, "X-User-ID": uid }
  });
  return res.json();
};

export const updatePreferences = async (uid: string, token: string, data: any) => {
  const res = await fetch(`${BASE_URL}/auth/profile/preferences`, {
    method: "PUT",
    headers: { "Content-Type": "application/json", "Authorization": `Bearer ${token}`, "X-User-ID": uid },
    body: JSON.stringify(data)
  });
  return res.json();
};

// ============ Chat ============
export const getHistory = async (user_id: string) => {
  const res = await fetch(`${BASE_URL}/chat/history/${user_id}`);
  return res.json();
};

export const sendMessage = async (message: string, user_id: string) => {
  const res = await fetch(`${BASE_URL}/chat/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, user_id })
  });
  return res.json();
};

export const sendMessageWithMode = async (message: string, mode: string, user_id: string) => {
  const res = await fetch(`${BASE_URL}/chat/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, user_id, mode })
  });
  return res.json();
};

export const getAvailableModes = async () => {
  const res = await fetch(`${BASE_URL}/chat/modes`);
  return res.json();
};

export const deleteChat = async (user_id: string, index: number) => {
  const res = await fetch(`${BASE_URL}/chat/delete`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_id, index })
  });
  return res.json();
};

export const clearAllChats = async (user_id: string) => {
  const res = await fetch(`${BASE_URL}/chat/clear`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_id })
  });
  return res.json();
};

// ============ Feedback ============
export const submitFeedback = async (message_id: string, user_id: string, rating: number, mode: string, comments?: string) => {
  const res = await fetch(`${BASE_URL}/chat/feedback`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message_id, user_id, rating, mode, comments })
  });
  return res.json();
};

export const getFeedbackStats = async (mode?: string) => {
  const url = mode ? `${BASE_URL}/chat/feedback/mode/${mode}` : `${BASE_URL}/chat/feedback/stats`;
  const res = await fetch(url);
  return res.json();
};

export const getUserFeedback = async (user_id: string) => {
  const res = await fetch(`${BASE_URL}/chat/feedback/user/${user_id}`);
  return res.json();
};

// ============ RAG ============
export const ragRetrieve = async (query: string) => {
  const res = await fetch(`${BASE_URL}/chat/rag/retrieve`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query })
  });
  return res.json();
};

// ============ Medicine ============
export const getMedicine = async (condition: string) => {
  const res = await fetch(`${BASE_URL}/medicine/recommend`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ condition })
  });
  return res.json();
};

export const getPrices = async (medicine: string) => {
  const res = await fetch(`${BASE_URL}/medicine/price`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ medicine })
  });
  return res.json();
};

// ============ Report ============
export const uploadReport = async (file: File) => {
  const formData = new FormData();
  formData.append("file", file);
  const res = await fetch(`${BASE_URL}/report/upload`, { method: "POST", body: formData });
  return res.json();
};

export const uploadAndAnalyzeReport = async (file: File) => {
  const formData = new FormData();
  formData.append("file", file);
  const res = await fetch(`${BASE_URL}/report/upload-and-analyze`, { method: "POST", body: formData });
  return res.json();
};

export const analyzeReport = async (text: string, file_path?: string) => {
  const res = await fetch(`${BASE_URL}/report/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, file_path })
  });
  return res.json();
};

// ============ Reminders ============
export const addReminder = async (data: any) => {
  const res = await fetch(`${BASE_URL}/reminder/add`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data)
  });
  return res.json();
};

export const getReminders = async (user_id: string) => {
  const res = await fetch(`${BASE_URL}/reminder/get/${user_id}`);
  return res.json();
};

export const deleteReminder = async (user_id: string, index: number) => {
  const res = await fetch(`${BASE_URL}/reminder/delete`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_id, index })
  });
  return res.json();
};

// ============ Location ============
export const getLocationAdvice = async (lat: number, lon: number) => {
  const res = await fetch(`${BASE_URL}/location/advice`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ latitude: lat, longitude: lon })
  });
  return res.json();
};

// ============ Health (NEW) ============
export const calculateBMI = async (height_cm: number, weight_kg: number) => {
  const res = await fetch(`${BASE_URL}/health/bmi`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ height_cm, weight_kg })
  });
  return res.json();
};

export const getDietAdvice = async (profile: any) => {
  const res = await fetch(`${BASE_URL}/health/diet`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ profile })
  });
  return res.json();
};

export const getHealthRecords = async (user_id: string) => {
  const res = await fetch(`${BASE_URL}/health/records/${user_id}`);
  return res.json();
};

export const saveHealthRecord = async (user_id: string, type: string, data: any) => {
  const res = await fetch(`${BASE_URL}/health/records`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_id, type, data })
  });
  return res.json();
};

export const deleteHealthRecord = async (user_id: string, record_id: number) => {
  const res = await fetch(`${BASE_URL}/health/records/delete`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_id, record_id })
  });
  return res.json();
};

// ============ Admin (NEW) ============
export const getAdminStats = async () => {
  const res = await fetch(`${BASE_URL}/admin/stats`);
  return res.json();
};

export const getAdminUsers = async () => {
  const res = await fetch(`${BASE_URL}/admin/users`);
  return res.json();
};

export const getAdminAnalytics = async () => {
  const res = await fetch(`${BASE_URL}/admin/analytics`);
  return res.json();
};

export const getAdminFeedback = async () => {
  const res = await fetch(`${BASE_URL}/admin/feedback`);
  return res.json();
};

// ============ Personalization ============
export const getPersonalizationContext = async (uid: string, token: string) => {
  const res = await fetch(`${BASE_URL}/auth/profile/personalization`, {
    headers: { "Authorization": `Bearer ${token}`, "X-User-ID": uid }
  });
  return res.json();
};

export const addMedicalHistory = async (uid: string, token: string, historyType: string, data: any) => {
  const res = await fetch(`${BASE_URL}/auth/profile/medical-history/${historyType}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "Authorization": `Bearer ${token}`, "X-User-ID": uid },
    body: JSON.stringify(data)
  });
  return res.json();
};