import React from "react";
import {
  FaHeartbeat,
  FaStethoscope,
  FaPills,
  FaFirstAid,
  FaBrain
} from "react-icons/fa";
import "./ChatModeSelector.css";

interface ChatModeSelectorProps {
  selectedMode: string;
  onModeChange: (mode: string) => void;
}

const modes = [
  {
    id: "general",
    label: "General",
    icon: FaHeartbeat,
    description: "General health Q&A",
    color: "#3498db"
  },
  {
    id: "symptom_checker",
    label: "Symptoms",
    icon: FaStethoscope,
    description: "Analyze symptoms",
    color: "#e74c3c"
  },
  {
    id: "medicine",
    label: "Medicine",
    icon: FaPills,
    description: "Drug information",
    color: "#9b59b6"
  },
  {
    id: "first_aid",
    label: "First Aid",
    icon: FaFirstAid,
    description: "Emergency procedures",
    color: "#f39c12"
  },
  {
    id: "mental_health",
    label: "Mental Health",
    icon: FaBrain,
    description: "Wellness support",
    color: "#1abc9c"
  }
];

export default function ChatModeSelector({
  selectedMode,
  onModeChange
}: ChatModeSelectorProps) {
  return (
    <div className="mode-selector">
      <div className="mode-header">
        <h3>Chat Mode</h3>
        <span className="current-mode">{selectedMode}</span>
      </div>

      <div className="mode-buttons">
        {modes.map((mode) => {
          const IconComponent = mode.icon;
          const isSelected = selectedMode === mode.id;

          return (
            <button
              key={mode.id}
              className={`mode-btn ${isSelected ? "active" : ""}`}
              onClick={() => onModeChange(mode.id)}
              title={mode.description}
              style={isSelected ? { borderColor: mode.color } : {}}
            >
              <IconComponent className="mode-icon" />
              <span className="mode-label">{mode.label}</span>
            </button>
          );
        })}
      </div>

      <div className="mode-info">
        {modes.find((m) => m.id === selectedMode) && (
          <div className="info-box">
            <p className="info-description">
              {modes.find((m) => m.id === selectedMode)?.description}
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
