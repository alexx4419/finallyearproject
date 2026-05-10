import { useState, useEffect, useRef } from "react";
import {
  sendMessageWithMode, getHistory, getMedicine, uploadAndAnalyzeReport,
  addReminder, getReminders, deleteReminder, getPrices, getLocationAdvice,
  submitFeedback, deleteChat, saveHealthRecord
} from "./api";
import { auth } from "./firebase";
import ReactMarkdown from "react-markdown";
import { FaMicrophone, FaPaperPlane, FaBell, FaTrash, FaThumbsUp, FaThumbsDown, FaUpload } from "react-icons/fa";
import ChatModeSelector from "./ChatModeSelector";

const QUICK_ACTIONS = [
  { label: "🤒 Check Symptoms", message: "I have some symptoms I want to check", mode: "symptom_checker" },
  { label: "💊 Medicine Info", message: "Tell me about medicine safety and dosage", mode: "medicine" },
  { label: "🧠 Mental Health", message: "I need some mental wellness support", mode: "mental_health" },
  { label: "🚑 First Aid", message: "I need first aid guidance", mode: "first_aid" },
  { label: "🥗 Diet Advice", message: "Give me diet and nutrition advice", mode: "general" },
  { label: "❓ General Health", message: "I have a general health question", mode: "general" },
];

const EMERGENCY_HELPLINES = [
  { name: "Emergency", number: "112" },
  { name: "Ambulance", number: "102" },
  { name: "iCall", number: "9152987821" },
  { name: "AIIMS", number: "011-26588500" },
];

export default function ChatPage() {
  const [isSending, setIsSending] = useState(false);
  const [isTyping, setIsTyping] = useState(false);
  const [showSidebar, setShowSidebar] = useState(true);
  const [showRightPanel, setShowRightPanel] = useState(true);
  const [message, setMessage] = useState("");
  const [chat, setChat] = useState<any[]>([]);
  const [history, setHistory] = useState<any[]>([]);
  const [reminders, setReminders] = useState<any[]>([]);
  const [doctors, setDoctors] = useState<any[]>([]);
  const [doctorFetched, setDoctorFetched] = useState(false);
  const [newMedicine, setNewMedicine] = useState("");
  const [reminderTime, setReminderTime] = useState("");
  const [reminderType, setReminderType] = useState("daily");
  const [reminderDay, setReminderDay] = useState("Monday");
  const [selectedMode, setSelectedMode] = useState("general");
  const [feedbackState, setFeedbackState] = useState<Record<string, number>>({});
  const [showCrisisBanner, setShowCrisisBanner] = useState(false);
  const [uploading, setUploading] = useState(false);

  const chatEndRef = useRef<HTMLDivElement>(null);
  const speakingRef = useRef(false);
  const user_id = auth.currentUser?.uid || "guest";

  // Auto-scroll
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [chat, isTyping]);

  // Load history
  const loadHistory = async () => {
    if (!user_id) return;
    try {
      const res = await getHistory(user_id);
      const payload = res?.data ? res.data : res;
      let raw: any[] = Array.isArray(payload) ? payload : Array.isArray(payload?.history) ? payload.history : Array.isArray(payload?.data) ? payload.data : [];
      setHistory(raw.map((h: any) => [{ type: "user", text: h.user || h.message || "" }, { type: "bot", text: h.bot || h.reply || "" }]));
    } catch { setHistory([]); }
  };

  useEffect(() => { loadHistory(); }, [user_id]);

  // Location
  useEffect(() => {
    if (doctorFetched || !navigator.geolocation) return;
    navigator.geolocation.getCurrentPosition(async (pos) => {
      try {
        const res = await getLocationAdvice(pos.coords.latitude, pos.coords.longitude);
        setDoctors(res.doctors || []);
        setDoctorFetched(true);
      } catch { }
    });
  }, [doctorFetched]);

  // Reminders
  useEffect(() => {
    if (!user_id) return;
    getReminders(user_id).then(res => setReminders(res.reminders || []));
  }, [user_id]);

  // Request Notification permission
  useEffect(() => {
    if ("Notification" in window && Notification.permission !== "granted" && Notification.permission !== "denied") {
      Notification.requestPermission();
    }
  }, []);

  // Reminder trigger
  useEffect(() => {
    const interval = setInterval(() => {
      const now = new Date();
      const time = now.toTimeString().slice(0, 5);
      const day = now.toLocaleString("en-US", { weekday: "long" });
      reminders.forEach((r: any) => {
        if (
          (r.type === "daily" && r.time === time) || 
          (r.type === "weekly" && r.day === day && r.time === time) ||
          (r.type === "once" && r.time === time)
        ) {
          
          const reminderMsg = `Reminder: ${r.medicine}`;
          
          // Trigger Web Push Notification
          if ("Notification" in window && Notification.permission === "granted") {
            new Notification("Medical Health Reminder", {
              body: reminderMsg,
              icon: "/favicon.ico" // assuming there's an icon, or fallback
            });
          }

          // Also trigger voice
          speakLoop(reminderMsg);
        }
      });
    }, 5000);
    return () => clearInterval(interval);
  }, [reminders]);

  const speakLoop = (text: string) => {
    speakingRef.current = true;
    const loop = () => { if (!speakingRef.current) return; const u = new SpeechSynthesisUtterance(text); u.onend = loop; speechSynthesis.speak(u); };
    loop();
  };
  const stopSpeaking = () => { speakingRef.current = false; speechSynthesis.cancel(); };

  // Reminder handlers
  const handleAddReminder = async () => {
    if (!newMedicine || !reminderTime) return alert("Fill medicine & time");
    await addReminder({ user_id, medicine: newMedicine, type: reminderType, time: reminderTime, day: reminderType === "weekly" ? reminderDay : null });
    const res = await getReminders(user_id);
    setReminders(res.reminders || []);
    setNewMedicine(""); setReminderTime("");
  };
  const removeReminder = async (i: number) => {
    await deleteReminder(user_id, i);
    const res = await getReminders(user_id);
    setReminders(res.reminders || []);
  };

  // Quick action
  const handleQuickAction = (action: typeof QUICK_ACTIONS[0]) => {
    setSelectedMode(action.mode);
    setMessage(action.message);
  };

  // Send message
  const handleSend = async () => {
    if (!message.trim() || isSending) return;
    setIsSending(true);
    const userMessage = message;
    setChat(prev => [...prev, { type: "user", text: userMessage }]);
    setMessage("");
    setIsTyping(true);

    try {
      const chatRes = await sendMessageWithMode(userMessage, selectedMode, user_id);

      // Check for crisis
      if (chatRes.crisis_alert) setShowCrisisBanner(true);

      let medicinesWithPrices: any[] = [];
      const medRes = await getMedicine(userMessage);
      if (medRes?.data) {
        medicinesWithPrices = await Promise.all(
          medRes.data.map(async (m: any) => {
            const priceRes = await getPrices(m.name);
            return { ...m, prices: priceRes?.data || priceRes };
          })
        );
      }

      setIsTyping(false);
      setChat(prev => [...prev, {
        type: "bot",
        data: {
          main: chatRes.reply,
          medicines: medicinesWithPrices,
          messageId: chatRes.message_id,
          mode: chatRes.mode,
          ragContext: chatRes.rag_context || [],
          severity: chatRes.severity,
          recommendation: chatRes.recommendation,
          crisisAlert: chatRes.crisis_alert,
          crisisResources: chatRes.crisis_resources || []
        }
      }]);

      // Save to health records if symptom mode
      if (selectedMode === "symptom_checker") {
        await saveHealthRecord(user_id, "symptom", { symptoms: userMessage, severity: chatRes.severity, recommendation: chatRes.recommendation });
      }

      await loadHistory();
    } catch (err) {
      setIsTyping(false);
      setChat(prev => [...prev, { type: "bot", text: "⚠️ Could not reach the server. Please make sure the backend is running on port 5000." }]);
    }
    setIsSending(false);
  };

  const handleKeyPress = (e: any) => { if (e.key === "Enter" && !e.shiftKey && !isSending) { e.preventDefault(); handleSend(); } };

  const startListening = () => {
    const SR = (window as any).webkitSpeechRecognition;
    if (!SR) return alert("Speech recognition not supported in this browser");
    const recog = new SR();
    recog.start();
    recog.onresult = (e: any) => setMessage(e.results[0][0].transcript);
  };

  const handleUpload = async (e: any) => {
    const file = e.target.files[0];
    if (!file) return;
    setUploading(true);
    setChat(prev => [...prev, { type: "user", text: `📎 Uploaded: ${file.name}` }]);
    setIsTyping(true);
    try {
      const result = await uploadAndAnalyzeReport(file);
      setIsTyping(false);
      setChat(prev => [...prev, { type: "bot", text: result.analysis || "Report analyzed. Please check your Health Records." }]);
      await saveHealthRecord(user_id, "report", { file_name: file.name, analysis: result.analysis, key_findings: result.key_findings || [] });
    } catch {
      setIsTyping(false);
      setChat(prev => [...prev, { type: "bot", text: "⚠️ Report upload failed. Please check backend connection." }]);
    }
    setUploading(false);
  };

  const handleDeleteHistory = async (index: number) => {
    if (!window.confirm("Delete this chat?")) return;
    await deleteChat(user_id, index);
    loadHistory();
  };

  const handleFeedback = async (messageId: string, rating: number) => {
    try {
      await submitFeedback(messageId, user_id, rating, selectedMode);
      setFeedbackState(prev => ({ ...prev, [messageId]: rating }));
    } catch (err) { console.error(err); }
  };

  return (
    <div className="chat-container">

      {/* Crisis Banner */}
      {showCrisisBanner && (
        <div className="crisis-banner">
          <div className="crisis-content">
            <span className="crisis-pulse">🚨</span>
            <div>
              <strong>Crisis Support Resources</strong>
              <div className="crisis-helplines">
                {EMERGENCY_HELPLINES.map((h, i) => (
                  <a key={i} href={`tel:${h.number}`} className="crisis-link">{h.name}: {h.number}</a>
                ))}
              </div>
            </div>
            <button className="crisis-close" onClick={() => setShowCrisisBanner(false)}>✕</button>
          </div>
        </div>
      )}

      {/* LEFT SIDEBAR */}
      {showSidebar && (
        <div className="chat-sidebar">
          <h3>History</h3>
          <button className="new-chat-btn" onClick={() => setChat([])}>+ New Chat</button>
          {history.length === 0
            ? <p style={{ color: "var(--text-muted)", fontSize: 13 }}>No history yet</p>
            : history.map((session, i) => (
              <div key={i} className="history-item-row" onClick={() => setChat(session)}>
                <span className="history-text">{session[0]?.text}</span>
                <button className="delete-history-btn" onClick={e => { e.stopPropagation(); handleDeleteHistory(i); }}>🗑</button>
              </div>
            ))
          }
        </div>
      )}

      {/* CENTER */}
      <div className="chat-main">
        <div className="chat-header">
          <div className="header-left">
            <button className="menu-btn" onClick={() => setShowSidebar(!showSidebar)}>☰</button>
            <h2>Medical Health Assistant</h2>
          </div>
          <div className="header-right">
            <button className="settings-btn" onClick={() => setShowRightPanel(!showRightPanel)}>⚙</button>
          </div>
        </div>

        {/* Mode Selector */}
        <div style={{ padding: "12px 24px", background: "var(--bg-page)", borderBottom: "1px solid var(--border-color)" }}>
          <ChatModeSelector selectedMode={selectedMode} onModeChange={setSelectedMode} />
        </div>

        {/* Quick Actions */}
        {chat.length === 0 && (
          <div className="quick-actions">
            <h3 style={{ marginBottom: "var(--space-4)", color: "var(--text-primary)" }}>Quick Start:</h3>
            <div className="quick-actions-grid">
              {QUICK_ACTIONS.map((action, i) => (
                <button 
                  key={i} 
                  className={`quick-action-btn quick-action-${action.mode}`} 
                  onClick={() => handleQuickAction(action)}
                >
                  <span className="quick-action-icon">{action.label.split(' ')[0]}</span>
                  <span className="quick-action-text">{action.label.split(' ').slice(1).join(' ')}</span>
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Chat Messages */}
        <div className="chat-messages">
          {chat.length === 0 && (
            <div className="chat-welcome">
              <div className="welcome-icon">⚕️</div>
              <h3>How can I help you today?</h3>
              <p>Ask me anything about your health, symptoms, medicines, or mental wellness.</p>
            </div>
          )}

          {chat.map((msg, i) => (
            <div key={i} className={`message ${msg.type}`}>
              {msg.type === "user" && (
                <div className="message-content">{msg.text}</div>
              )}

              {msg.type === "bot" && (
                <div className="message-content">
                  {/* Crisis Alert */}
                  {msg.data?.crisisAlert && (
                    <div className="crisis-card">
                      <span>🚨 MENTAL HEALTH CRISIS — YOU ARE NOT ALONE</span>
                      <div className="crisis-resources">
                        {(msg.data?.crisisResources || EMERGENCY_HELPLINES.map(h => `${h.name}: ${h.number}`)).map((r: string, idx: number) => (
                          <div key={idx} className="crisis-resource-item">• {r}</div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Severity Badge */}
                  {msg.data?.severity && (
                    <div className={`severity-badge severity-${msg.data.severity}`}>
                      Severity: {msg.data.severity.toUpperCase()}
                    </div>
                  )}

                  {/* Main response */}
                  <ReactMarkdown>{msg.data?.main || msg.text || ""}</ReactMarkdown>

                  {/* Recommendation */}
                  {msg.data?.recommendation && (
                    <div className="recommendation-box">
                      <strong>💡 Recommendation:</strong> {msg.data.recommendation}
                    </div>
                  )}

                  {/* RAG Context */}
                  {msg.data?.ragContext?.length > 0 && (
                    <div className="rag-context">
                      <strong>📚 Medical Context:</strong>
                      {msg.data.ragContext.map((ctx: any, idx: number) => (
                        <div key={idx}>• {ctx.category} ({ctx.source})</div>
                      ))}
                    </div>
                  )}

                  {/* Feedback */}
                  {msg.data?.messageId && (
                    <div className="feedback-row">
                      <button
                        className={`feedback-btn${feedbackState[msg.data.messageId] === 1 ? " feedback-active-good" : ""}`}
                        onClick={() => handleFeedback(msg.data.messageId, 1)}
                      ><FaThumbsUp /> Helpful</button>
                      <button
                        className={`feedback-btn${feedbackState[msg.data.messageId] === -1 ? " feedback-active-bad" : ""}`}
                        onClick={() => handleFeedback(msg.data.messageId, -1)}
                      ><FaThumbsDown /> Not Helpful</button>
                    </div>
                  )}

                  {/* Medicines */}
                  {msg.data?.medicines?.length > 0 && (
                    <div className="card">
                      <h4>💊 Medicines</h4>
                      {msg.data.medicines.map((m: any, idx: number) => (
                        <div key={idx} className="medicine-item">
                          <div className="medicine-header">
                            <strong>{m.name}</strong>
                          </div>
                          <div className="medicine-details">
                            {m.usage && <p><strong>Usage:</strong> {m.usage}</p>}
                            {m.dosage && <p><strong>Dosage:</strong> {m.dosage}</p>}
                            {m.precautions && <p className="text-warning"><strong>⚠️ Precautions:</strong> {m.precautions}</p>}
                          </div>
                          {m.prices?.prices && (() => {
                            const minPrice = Math.min(...m.prices.prices.map((p: any) => parseInt(p.price.replace("₹", ""))));
                            return (
                              <div className="price-list">
                                {m.prices.prices.map((p: any, pi: number) => {
                                  const val = parseInt(p.price.replace("₹", ""));
                                  return (
                                    <div key={pi} className={`price-chip${val === minPrice ? " best-price" : ""}`}>
                                      <span>{p.platform}</span><strong>{p.price}</strong>
                                    </div>
                                  );
                                })}
                              </div>
                            );
                          })()}
                          <button className="set-reminder-btn" onClick={() => { setNewMedicine(m.name); setShowRightPanel(true); }}>
                            <FaBell /> Set Reminder
                          </button>
                        </div>
                      ))}
                    </div>
                  )}

                  {/* Nearby Doctors */}
                  {doctors.length > 0 && (
                    <div className="card">
                      <h4>🏥 Nearby Doctors</h4>
                      {doctors.map((d: any, idx: number) => (
                        <div key={idx} className="doctor-card">
                          <div className="doctor-top"><strong>🏥 {d.name}</strong><span className="distance">{d.distance} km</span></div>
                          <div className="doctor-type">{d.type}</div>
                          <div className="doctor-address">📍 {d.address}</div>
                          <button className="map-btn" onClick={() => window.open(`https://www.google.com/maps?q=${d.lat},${d.lon}`, "_blank")}>🗺️ Open in Maps</button>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          ))}
          <div ref={chatEndRef} />
        </div>

        {/* Chat Input */}
        <div className="chat-input-container">
          <div className="chat-input-wrapper">
            <textarea
              className="chat-input"
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Type your health question..."
              rows={1}
            />
            <button className="send-btn" onClick={handleSend} disabled={isSending}>
              {isSending ? "..." : <FaPaperPlane />}
            </button>
            <button className="mic-btn" onClick={startListening} disabled={isSending}>
              <FaMicrophone />
            </button>
            <button className="upload-btn" onClick={() => document.getElementById('file-upload')?.click()} disabled={uploading}>
              <FaUpload />
            </button>
            <input
              id="file-upload"
              type="file"
              accept="image/*,.pdf,.txt"
              onChange={handleUpload}
              style={{ display: "none" }}
            />
          </div>
        </div>
      </div>

      {/* RIGHT PANEL */}
      {showRightPanel && (
        <div className="chat-right-panel">
          <h3>Reminders</h3>
          <div className="reminder-form">
            <input
              type="text"
              placeholder="Medicine name"
              value={newMedicine}
              onChange={(e: React.ChangeEvent<HTMLInputElement>) => setNewMedicine(e.target.value)}
            />
            <input
              type="time"
              placeholder="Time (e.g., 09:00)"
              value={reminderTime}
              onChange={(e: React.ChangeEvent<HTMLInputElement>) => setReminderTime(e.target.value)}
            />
            <select value={reminderType} onChange={(e: React.ChangeEvent<HTMLSelectElement>) => setReminderType(e.target.value)}>
              <option value="daily">Daily</option>
              <option value="weekly">Weekly</option>
              <option value="once">Once</option>
            </select>
            {reminderType === "weekly" && (
              <select value={reminderDay} onChange={(e: React.ChangeEvent<HTMLSelectElement>) => setReminderDay(e.target.value)}>
                <option value="Monday">Monday</option>
                <option value="Tuesday">Tuesday</option>
                <option value="Wednesday">Wednesday</option>
                <option value="Thursday">Thursday</option>
                <option value="Friday">Friday</option>
                <option value="Saturday">Saturday</option>
                <option value="Sunday">Sunday</option>
              </select>
            )}
            <button onClick={handleAddReminder}>Add Reminder</button>
          </div>

          <div className="reminder-list">
            <h4>Active Reminders</h4>
            {reminders.length === 0 ? (
              <p>No reminders set</p>
            ) : (
              reminders.map((r: any, i) => (
                <div key={i} className="reminder-item">
                  <div className="reminder-info">
                    <span className="reminder-name">{r.medicine}</span>
                    <span className="reminder-time">
                      {r.type === "weekly" ? `🗓 ${r.day}s at ${r.time}` : r.type === "once" ? `🕒 Once at ${r.time}` : `⏰ Daily at ${r.time}`}
                    </span>
                  </div>
                  <button className="delete-btn" onClick={() => removeReminder(i)}><FaTrash /></button>
                </div>
              ))
            )}
            {speakingRef.current && (
              <button onClick={stopSpeaking} className="stop-btn">⛔ Stop Alarm</button>
            )}
          </div>
        </div>
      )}
    </div>
  );
}