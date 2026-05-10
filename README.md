# Medical Health Bot

An AI-powered healthcare chatbot application with a React frontend and Python Flask backend, designed to provide personalized health recommendations, medicine information, health record management, and more.

## 🌟 Features

- **AI-Powered Chatbot** - Multiple conversation modes (General Health, Medicine Info, Symptom Analysis)
- **User Authentication** - Secure Firebase-based authentication
- **Health Records Management** - Store and manage personal health information
- **Medicine Database** - Search and get information about medicines
- **Medicine Price Lookup** - Find prices for medications
- **Health Reports** - Generate PDF reports of health data
- **Reminder System** - Set health reminders and notifications
- **Location-Based Services** - Find nearby healthcare facilities
- **Admin Dashboard** - Manage users and system settings
- **Feedback System** - User feedback collection and analysis

## 📋 Project Structure

```
medical-health-bot/
├── backend/                 # Python Flask backend
│   ├── routes/             # API endpoint handlers
│   ├── services/           # Business logic services
│   ├── models/             # Data models
│   ├── utils/              # Helper utilities
│   ├── firebase/           # Firebase configuration
│   ├── app.py              # Flask application entry point
│   └── requirements.txt     # Python dependencies
├── src/                    # React frontend
│   ├── pages/              # Page components
│   ├── components/         # Reusable components
│   ├── App.tsx             # Main application component
│   └── main.tsx            # Application entry point
├── docker-compose.yml      # Docker compose configuration
├── package.json            # Node.js dependencies
└── tsconfig.json           # TypeScript configuration
```

## 🚀 Quick Start

### Prerequisites
- **Node.js** (v18+)
- **Python** (3.8+)
- **npm** or **yarn**
- **Docker** (optional)

### Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/alexx4419/finallyearproject.git
   cd finallyearproject/medical-health-bot
   ```

2. **Install backend dependencies:**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

3. **Install frontend dependencies:**
   ```bash
   npm install
   ```

4. **Configure environment variables:**
   
   Create `.env` file in the `backend/` directory:
   ```env
   FLASK_ENV=development
   OPENROUTER_API_KEY=your_api_key_here
   FIREBASE_API_KEY=your_firebase_key
   DATABASE_URL=your_database_url
   ```

5. **Start the application:**
   ```bash
   # Terminal 1 - Start Flask backend
   cd backend
   python app.py
   
   # Terminal 2 - Start React frontend
   npm run dev
   ```

6. **Access the application:**
   - Frontend: `http://localhost:5173`
   - Backend API: `http://localhost:5000`

## 🐳 Docker Setup

Run the entire application using Docker Compose:

```bash
docker-compose up
```

This will start:
- Flask backend on port 5000
- React frontend on port 5173
- Database services as needed

## 📚 Documentation

- [Feature Implementation Guide](./medical-health-bot/FEATURE_IMPLEMENTATION_README.md)
- [Authentication & Profile Features](./medical-health-bot/AUTH_AND_PROFILE_FEATURES.md)
- [Setup & Run Instructions](./SETUP_AND_RUN.md)
- [Troubleshooting Guide](./STARTUP_TROUBLESHOOTING.md)
- [Phase 2 Implementation](./PHASE2_IMPLEMENTATION.md)

## 🛠 Technology Stack

### Frontend
- **React** (v18+) with TypeScript
- **Vite** - Build tool
- **CSS** - Styling
- **Firebase** - Authentication & Database

### Backend
- **Flask** - Python web framework
- **Python** (3.8+)
- **Firebase Admin SDK** - Backend authentication
- **Firestore** - NoSQL database
- **OpenRouter API** - LLM integration

### Deployment
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration

## 🔑 API Endpoints

### Authentication
- `POST /auth/signup` - Register new user
- `POST /auth/login` - User login
- `POST /auth/logout` - User logout

### Chat
- `POST /chat/message` - Send chat message
- `GET /chat/history` - Get chat history

### Health Records
- `GET /health/records` - Get health records
- `POST /health/records` - Add new health record
- `PUT /health/records/<id>` - Update health record

### Medicine
- `GET /medicine/search` - Search medicines
- `GET /medicine/prices` - Get medicine prices

### Admin
- `GET /admin/users` - List all users
- `PUT /admin/users/<id>` - Update user

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👨‍💻 Author

**Ekank** - Final Year Project

## 📧 Support

For issues, questions, or suggestions, please open an issue on GitHub or contact the project maintainer.

## 🔐 Security Notes

- Never commit `.env` files or API keys to the repository
- Always use environment variables for sensitive data
- Keep dependencies updated regularly
- Use strong passwords and secure authentication methods

---

**Last Updated:** May 10, 2026

For more detailed information about setting up and running the project, refer to the documentation files in the root directory.
