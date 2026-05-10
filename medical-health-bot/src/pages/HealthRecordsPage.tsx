import { useState, useEffect, useRef } from "react";
import { auth } from "../firebase";
import { getHealthRecords, saveHealthRecord, deleteHealthRecord, uploadAndAnalyzeReport } from "../api";

const RECORD_ICONS: any = {
  report: "📄", symptom: "🩺", medicine: "💊", bmi: "⚖️", general: "📋", appointment: "📅"
};

export default function HealthRecordsPage() {
  const [records, setRecords] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [selectedRecord, setSelectedRecord] = useState<any>(null);
  const [filterType, setFilterType] = useState("all");
  const [dragActive, setDragActive] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  const user_id = auth.currentUser?.uid || "guest";

  useEffect(() => {
    loadRecords();
  }, []);

  const loadRecords = async () => {
    try {
      const res = await getHealthRecords(user_id);
      setRecords((res.records || []).reverse());
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    
    // Validate file size (10MB)
    if (file.size > 10 * 1024 * 1024) {
      alert("File is too large. Maximum size is 10MB.");
      if (fileRef.current) fileRef.current.value = "";
      return;
    }
    
    // Validate file type
    const allowedTypes = ['application/pdf', 'image/png', 'image/jpeg', 'image/jpg', 'text/plain'];
    if (!allowedTypes.includes(file.type) && !file.name.match(/\.(pdf|png|jpg|jpeg|txt)$/i)) {
      alert("Invalid file type. Please upload PDF, PNG, JPG, or TXT files.");
      if (fileRef.current) fileRef.current.value = "";
      return;
    }
    
    setUploading(true);
    try {
      const result = await uploadAndAnalyzeReport(file);
      
      if (result.error) {
        throw new Error(result.error);
      }
      
      // Save as health record
      await saveHealthRecord(user_id, "report", {
        file_name: file.name,
        analysis: result.analysis,
        key_findings: result.key_findings || [],
        recommendations: result.recommendations || [],
        extracted_text: result.extracted_text || ""
      });
      
      await loadRecords();
      alert("✅ Report uploaded and analyzed successfully!");
    } catch (e: any) {
      console.error(e);
      alert(`Upload failed: ${e.message || "Unknown error. Please try again."}`);
    }
    setUploading(false);
    if (fileRef.current) fileRef.current.value = "";
  };

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      // Create a synthetic event to reuse the upload handler
      const syntheticEvent = {
        target: { files: [file] }
      } as React.ChangeEvent<HTMLInputElement>;
      handleUpload(syntheticEvent);
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm("Delete this record?")) return;
    await deleteHealthRecord(user_id, id);
    setRecords(prev => prev.filter(r => r.id !== id));
    if (selectedRecord?.id === id) setSelectedRecord(null);
  };

  const filtered = filterType === "all" ? records : records.filter(r => r.type === filterType);

  if (loading) return <div className="page-loading"><div className="spinner"></div><p>Loading records...</p></div>;

  return (
    <div className="page-container">
      <div className="page-header">
        <h1 className="page-title">📋 Health Records</h1>
        <p className="page-subtitle">Your complete medical history timeline</p>
      </div>

      <div className="records-toolbar">
        <div className="filter-tabs">
          {["all", "report", "bmi", "symptom", "medicine"].map(type => (
            <button key={type} className={`filter-tab${filterType === type ? " active" : ""}`} onClick={() => setFilterType(type)}>
              {RECORD_ICONS[type] || "📋"} {type.charAt(0).toUpperCase() + type.slice(1)}
            </button>
          ))}
        </div>
        <label className="upload-report-btn">
          {uploading ? "⏳ Uploading..." : "📤 Upload Report"}
          <input ref={fileRef} type="file" hidden accept=".pdf,.png,.jpg,.jpeg,.txt" onChange={handleUpload} disabled={uploading} />
        </label>
      </div>

      {/* Drag and Drop Upload Area */}
      <div 
        className={`drag-drop-area ${dragActive ? "active" : ""} ${uploading ? "uploading" : ""}`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
      >
        <div className="drag-drop-content">
          <div className="upload-icon">📄</div>
          <h3>{uploading ? "Processing Report..." : "Upload Medical Report"}</h3>
          <p>
            {uploading 
              ? "Analyzing your report with AI..." 
              : "Drag & drop your medical report here, or click to browse"
            }
          </p>
          <p className="supported-formats">Supported: PDF, PNG, JPG, TXT (Max 10MB)</p>
          {!uploading && (
            <label className="btn-primary" style={{ cursor: "pointer", marginTop: "10px" }}>
              Choose File
              <input type="file" hidden accept=".pdf,.png,.jpg,.jpeg,.txt" onChange={handleUpload} />
            </label>
          )}
        </div>
      </div>

      {filtered.length === 0 ? (
        <div className="empty-records">
          <div className="empty-icon">📋</div>
          <h3>No records yet</h3>
          <p>Upload a medical report or use the chatbot to start building your health timeline.</p>
          <label className="btn-primary" style={{ cursor: "pointer" }}>
            📤 Upload Your First Report
            <input type="file" hidden accept=".pdf,.png,.jpg,.jpeg,.txt" onChange={handleUpload} />
          </label>
        </div>
      ) : (
        <div className="records-layout">
          {/* Timeline */}
          <div className="records-timeline">
            {filtered.map((record, i) => (
              <div
                key={record.id}
                className={`timeline-item${selectedRecord?.id === record.id ? " selected" : ""}`}
                onClick={() => setSelectedRecord(record)}
              >
                <div className="timeline-dot" style={{ animationDelay: `${i * 0.05}s` }}>
                  {RECORD_ICONS[record.type] || "📋"}
                </div>
                <div className="timeline-content">
                  <div className="timeline-header">
                    <span className="timeline-type">{record.type.toUpperCase()}</span>
                    <span className="timeline-date">{record.date}</span>
                  </div>
                  <div className="timeline-preview">
                    {record.type === "report" && <span>{record.data?.file_name || "Medical Report"}</span>}
                    {record.type === "bmi" && <span>BMI: <strong>{record.data?.bmi}</strong> — {record.data?.category}</span>}
                    {record.type === "symptom" && <span>{String(record.data?.symptoms || "").slice(0, 50)}...</span>}
                    {record.type === "medicine" && <span>{record.data?.name || "Medicine record"}</span>}
                    {!["report","bmi","symptom","medicine"].includes(record.type) && <span>{JSON.stringify(record.data).slice(0, 60)}...</span>}
                  </div>
                </div>
                <button className="record-delete-btn" onClick={e => { e.stopPropagation(); handleDelete(record.id); }}>✕</button>
              </div>
            ))}
          </div>

          {/* Detail Panel */}
          {selectedRecord && (
            <div className="record-detail">
              <div className="record-detail-header">
                <span className="record-detail-icon">{RECORD_ICONS[selectedRecord.type] || "📋"}</span>
                <div>
                  <h3>{selectedRecord.type.toUpperCase()} RECORD</h3>
                  <span className="text-muted">{selectedRecord.timestamp?.slice(0, 19).replace("T", " ")}</span>
                </div>
              </div>

              {selectedRecord.type === "report" && (
                <div className="record-detail-body">
                  <h4>📄 {selectedRecord.data?.file_name}</h4>
                  <div className="analysis-box">
                    <pre className="analysis-text">{selectedRecord.data?.analysis}</pre>
                  </div>
                  {selectedRecord.data?.key_findings?.length > 0 && (
                    <div className="findings-section">
                      <h5>🔍 Key Findings</h5>
                      {selectedRecord.data.key_findings.map((f: any, i: number) => (
                        <div key={i} className="finding-item">
                          <span>{f.name}</span>: <strong>{f.value} {f.unit}</strong>
                        </div>
                      ))}
                    </div>
                  )}
                  {selectedRecord.data?.recommendations?.length > 0 && (
                    <div className="recommendations-section">
                      <h5>💡 Recommendations</h5>
                      {selectedRecord.data.recommendations.map((r: string, i: number) => (
                        <p key={i} className="rec-item">• {r}</p>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {selectedRecord.type === "bmi" && (
                <div className="record-detail-body">
                  <div className="bmi-detail-row">
                    <span>BMI Score</span><strong>{selectedRecord.data?.bmi}</strong>
                  </div>
                  <div className="bmi-detail-row">
                    <span>Category</span><strong>{selectedRecord.data?.category}</strong>
                  </div>
                  <div className="bmi-detail-row">
                    <span>Height</span><strong>{selectedRecord.data?.height} cm</strong>
                  </div>
                  <div className="bmi-detail-row">
                    <span>Weight</span><strong>{selectedRecord.data?.weight} kg</strong>
                  </div>
                </div>
              )}

              {!["report","bmi"].includes(selectedRecord.type) && (
                <div className="record-detail-body">
                  <pre className="analysis-text">{JSON.stringify(selectedRecord.data, null, 2)}</pre>
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
