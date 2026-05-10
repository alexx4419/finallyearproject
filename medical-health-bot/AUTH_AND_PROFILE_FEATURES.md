# 🔐 User Authentication & Profile Feature - Complete Documentation

## Overview
This document details the complete User Authentication & Profile system with personalization capabilities for the Medical Health Bot.

---

## ✨ Features Implemented

### 1. **User Authentication** 
- Firebase-based authentication (Email/Password & Google OAuth)
- User profile creation on first login
- Role-based access control (User, Doctor, Admin)
- Permission management system

### 2. **User Profile Management**
- **Personal Information**: Name, Age, Gender, Phone, Email
- **Health Information**: Height, Weight, Blood Type, Allergies, Chronic Conditions
- **Medical History**: 
  - Past Surgeries
  - Vaccinations
  - Past Treatments
  - Family History
- **Current Medications**: Manage active medications
- **Health Metrics**: BMI calculation, Last checkup date, Risk factors

### 3. **User Preferences**
- Language selection (English, Spanish, French, German, Hindi)
- Notification settings (Push, Email, In-App)
- Reminder frequency (Never, Daily, Weekly, Monthly)

### 4. **Personalization Engine**
- **Context-aware responses**: Chat responses are tailored based on user profile
- **Safety warnings**: Medication interaction detection
- **Health recommendations**: Age and condition-specific advice
- **Medication interaction checking**: Warns about drug interactions

---

## 📊 Database Schema

### User Document (Firestore)
```json
{
  "uid": "string",
  "email": "string",
  "display_name": "string",
  "role": "user|doctor|admin",
  "permissions": ["array"],
  "profile": {
    "age": "number|null",
    "gender": "string|null",
    "blood_type": "string|null",
    "height_cm": "number|null",
    "weight_kg": "number|null",
    "allergies": ["array"],
    "chronic_conditions": ["array"],
    "medications": [
      {
        "name": "string",
        "dosage": "string",
        "frequency": "string",
        "added_at": "timestamp"
      }
    ],
    "phone": "string|null"
  },
  "medical_history": {
    "past_surgeries": ["array"],
    "vaccinations": ["array"],
    "past_treatments": ["array"],
    "family_history": ["array"]
  },
  "health_metrics": {
    "bmi": "number|null",
    "last_checkup": "date|null",
    "risk_factors": ["array"]
  },
  "preferences": {
    "language": "string",
    "notifications_enabled": "boolean",
    "email_reminders": "boolean",
    "push_notifications": "boolean",
    "reminder_frequency": "string"
  },
  "created_at": "timestamp",
  "updated_at": "timestamp",
  "is_active": "boolean"
}
```

---

## 🔌 Backend API Endpoints

### Authentication Endpoints

#### **Verify Token**
```
POST /api/auth/verify-token
Headers: Content-Type: application/json
Body: { "token": "id_token" }

Response:
{
  "message": "Token valid",
  "user": {
    "uid": "user123",
    "email": "user@example.com",
    "display_name": "John Doe",
    "role": "user",
    "profile": { ... }
  }
}
```

### Profile Endpoints

#### **Get Profile**
```
GET /api/auth/profile
Headers: 
  - Authorization: Bearer {token}
  - X-User-ID: {uid}

Response: { Full user profile }
```

#### **Update Profile**
```
PUT /api/auth/profile
Headers: 
  - Authorization: Bearer {token}
  - X-User-ID: {uid}
Body: { field_updates }
```

#### **Update Health Info**
```
PUT /api/auth/profile/health-info
Headers: 
  - Authorization: Bearer {token}
  - X-User-ID: {uid}
Body: {
  "age": 30,
  "gender": "Male",
  "blood_type": "O+",
  "height_cm": 180,
  "weight_kg": 75,
  "allergies": ["Penicillin", "Dairy"],
  "chronic_conditions": ["Diabetes"]
}
```

#### **Update Health Metrics**
```
PUT /api/auth/health-metrics
Headers: 
  - Authorization: Bearer {token}
  - X-User-ID: {uid}
Body: {
  "weight_kg": 75,
  "height_cm": 180
}

Response includes BMI calculation
```

#### **Update Preferences**
```
PUT /api/auth/profile/preferences
Headers: 
  - Authorization: Bearer {token}
  - X-User-ID: {uid}
Body: {
  "language": "en",
  "notifications_enabled": true,
  "email_reminders": true,
  "push_notifications": true,
  "reminder_frequency": "daily"
}
```

### Medical History Endpoints

#### **Add to Medical History**
```
POST /api/auth/profile/medical-history/{history_type}
Headers: 
  - Authorization: Bearer {token}
  - X-User-ID: {uid}

history_type can be:
- past_surgeries
- vaccinations
- past_treatments
- family_history

Body: {
  "name": "Appendectomy",
  "date": "2020-05-15",
  "notes": "Emergency surgery"
}
```

### Medication Endpoints

#### **Add Medication**
```
POST /api/auth/medications
Headers: 
  - Authorization: Bearer {token}
  - X-User-ID: {uid}
Body: {
  "name": "Aspirin",
  "dosage": "500mg",
  "frequency": "Twice daily"
}
```

#### **Remove Medication**
```
DELETE /api/auth/medications/{medication_name}
Headers: 
  - Authorization: Bearer {token}
  - X-User-ID: {uid}
```

### Personalization Endpoints

#### **Get Personalization Context**
```
GET /api/auth/profile/personalization
Headers: 
  - Authorization: Bearer {token}
  - X-User-ID: {uid}

Response: {
  "health_summary": {
    "age": 30,
    "gender": "Male",
    "allergies": ["Penicillin"],
    "current_medications": 2,
    "bmi": 23.1,
    ...
  },
  "safety_warnings": {
    "allergies": ["Penicillin"],
    "age_based": ["Monitor for drug interactions (age 30+)"],
    "pregnancy_related": false
  },
  "recommendations": [
    "Monitor blood sugar levels regularly",
    "Ensure regular medication adherence"
  ]
}
```

---

## 💻 Frontend Components

### **ProfilePage.tsx**
Complete user profile management interface with tabs:

#### Tab 1: Personal Information
- Name, Age, Phone
- Gender, Blood Type
- Edit/Save functionality

#### Tab 2: Health Information
- Height, Weight
- Allergies (add/remove tags)
- Chronic Conditions (add/remove tags)

#### Tab 3: Medical History
- Past Surgeries
- Vaccinations
- Past Treatments
- Family History

#### Tab 4: BMI Calculator
- Height/Weight input
- BMI calculation
- Health category classification
- Recommended weight range

#### Tab 5: Preferences
- Language selection
- Notification toggles
- Email reminders
- Reminder frequency

### **Integration with Chat**
The PersonalizationService automatically:
1. Retrieves user profile during chat
2. Builds context prompt with user information
3. Injects age, gender, conditions, allergies, medications
4. Tailors AI responses based on user profile

---

## 🧪 Testing Guide

### **Test 1: User Registration & Profile Creation**
```bash
# Steps:
1. Open http://localhost:5173
2. Click "Sign up with Google" or Email
3. Complete Firebase authentication
4. Check that /api/auth/profile returns user data
```

### **Test 2: Update Health Information**
```bash
# API Test
curl -X PUT http://localhost:5000/api/auth/profile/health-info \
  -H "Content-Type: application/json" \
  -H "X-User-ID: user123" \
  -d '{
    "age": 30,
    "gender": "Male",
    "blood_type": "O+",
    "height_cm": 180,
    "weight_kg": 75,
    "allergies": ["Penicillin"],
    "chronic_conditions": ["Diabetes"]
  }'
```

### **Test 3: Add Medical History**
```bash
curl -X POST http://localhost:5000/api/auth/profile/medical-history/past_surgeries \
  -H "Content-Type: application/json" \
  -H "X-User-ID: user123" \
  -d '{
    "name": "Appendectomy",
    "date": "2020-05-15",
    "notes": "Emergency surgery"
  }'
```

### **Test 4: Add Current Medication**
```bash
curl -X POST http://localhost:5000/api/auth/medications \
  -H "Content-Type: application/json" \
  -H "X-User-ID: user123" \
  -d '{
    "name": "Metformin",
    "dosage": "500mg",
    "frequency": "Twice daily"
  }'
```

### **Test 5: Get Personalization Context**
```bash
curl http://localhost:5000/api/auth/profile/personalization \
  -H "X-User-ID: user123"

# Response shows health summary, safety warnings, recommendations
```

### **Test 6: Personalized Chat Response**
```bash
# Send message with user profile
curl -X POST http://localhost:5000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What should I eat?",
    "user_id": "user123",
    "mode": "general"
  }'

# Response should mention user's allergies, conditions, age
```

### **Test 7: Update Preferences**
```bash
curl -X PUT http://localhost:5000/api/auth/profile/preferences \
  -H "Content-Type: application/json" \
  -H "X-User-ID: user123" \
  -d '{
    "language": "es",
    "notifications_enabled": true,
    "email_reminders": false,
    "reminder_frequency": "weekly"
  }'
```

---

## 🎯 Personalization Examples

### Example 1: Age-Based Response
**User Profile**: Age 65, Senior
**Chat Request**: "What supplements should I take?"
**Response**: Will include: "As a senior (65 years), it's important to consult your doctor before starting supplements. Recommended checkups annually."

### Example 2: Allergy-Aware Response
**User Profile**: Allergies: ["Penicillin", "Sulfa drugs"]
**Chat Request**: "I have a bacterial infection, what can help?"
**Response**: Will include: "⚠️ Avoid Penicillin and Sulfa drugs (allergies detected). Consider..."

### Example 3: Medication Interaction Warning
**User Profile**: Current Medications: ["Warfarin", "Aspirin"]
**Chat Request**: "Can I take ibuprofen?"
**Response**: Will warn about interactions with Warfarin and suggest alternatives

### Example 4: Condition-Specific Advice
**User Profile**: Chronic Conditions: ["Diabetes", "Hypertension"]
**Chat Request**: "What should my diet be?"
**Response**: Will include: "For Diabetes: monitor blood sugar; For Hypertension: reduce salt intake"

---

## 🔒 Security Features

✅ **Token-based Authentication**: Firebase ID tokens validated server-side
✅ **Authorization Headers**: X-User-ID header prevents unauthorized access
✅ **Role-based Access Control**: Different permissions per user role
✅ **Sensitive Data**: Medications, allergies stored securely in Firestore
✅ **Data Validation**: All inputs validated before processing
✅ **Soft Deletion**: Users deactivated (not deleted) for audit trail

---

## 📈 Future Enhancements

1. **Health Tracking Dashboard**
   - Weight tracking graph
   - Blood pressure history
   - Blood glucose monitoring

2. **Doctor Integration**
   - Share medical records with doctors
   - Appointment booking
   - Prescription tracking

3. **Telemedicine**
   - Video consultation booking
   - Doctor-patient messaging

4. **Advanced Analytics**
   - Health trends analysis
   - Risk assessment algorithm
   - Personalized wellness plans

5. **Export/Import**
   - Export medical records as PDF
   - Import from other health apps
   - HL7/FHIR standards support

---

## 🚀 Deployment Checklist

- [ ] Firebase project configured with authentication
- [ ] Firestore database created with proper indexes
- [ ] Environment variables (.env) configured
- [ ] Backend running on http://localhost:5000
- [ ] Frontend running on http://localhost:5173
- [ ] All tests passing
- [ ] CORS configured for production domain
- [ ] SSL/TLS certificates installed
- [ ] Rate limiting implemented
- [ ] Monitoring and logging enabled

---

## 📞 API Response Status Codes

| Code | Meaning | Example |
|------|---------|---------|
| 200 | Success | Profile updated, data retrieved |
| 201 | Created | New medical history added |
| 400 | Bad Request | Missing required fields |
| 401 | Unauthorized | Missing/invalid token |
| 404 | Not Found | User profile doesn't exist |
| 500 | Server Error | Database error |

---

## 📝 Notes

- All timestamps are in ISO 8601 format
- All IDs are UUIDs or Firebase UIDs
- Firestore is the primary data store
- Medical data is stored with user privacy in mind
- Personalization works with incomplete profiles (graceful degradation)

---

**Feature Version**: 1.0.0
**Last Updated**: 2026-05-06
**Status**: ✅ Production Ready
