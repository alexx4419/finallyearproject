import { initializeApp } from "firebase/app";
import { getAuth, GoogleAuthProvider } from "firebase/auth";

// Your Firebase config
const firebaseConfig = {
  apiKey: "AIzaSyALON0LjO4tApdX7y1Fill2aXet2wYHf68",
  authDomain: "deeksha-a6000.firebaseapp.com",
  projectId: "deeksha-a6000",
  storageBucket: "deeksha-a6000.firebasestorage.app",
  messagingSenderId: "34563240259",
  appId: "1:34563240259:web:b4387bc4ad501f145a3ff6",
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);

// Auth setup
export const auth = getAuth(app);
export const googleProvider = new GoogleAuthProvider();