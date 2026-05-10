import { useState } from "react";
import { loginUser, registerUser, loginWithGoogle } from "./auth";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  return (
    <div className="login-page">
      <div className="login-card">
        <h1>Medical Health Assistant</h1>
        <p className="subtitle">Your trusted healthcare companion</p>

        <input
          type="email"
          placeholder="Email address"
          onChange={(e) => setEmail(e.target.value)}
        />

        <input
          type="password"
          placeholder="Password"
          onChange={(e) => setPassword(e.target.value)}
        />

        <button
          className="btn primary"
          onClick={() => loginUser(email, password)}
        >
          Sign In
        </button>

        <button
          className="btn secondary"
          onClick={() => registerUser(email, password)}
        >
          Create Account
        </button>

        <div className="divider"><span>OR</span></div>

        <button className="btn google" onClick={loginWithGoogle}>
          Continue with Google
        </button>
      </div>
    </div>
  );
}