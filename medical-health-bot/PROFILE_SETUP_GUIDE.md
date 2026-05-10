# 👤 Profile Setup & Usage Guide

## Quick Start: Setting Up Your Profile

### Step 1: Login
1. Open the app at `http://localhost:5173`
2. Sign up with Email or Google
3. You're automatically created a profile

### Step 2: Complete Your Profile (Optional but Recommended)
Click on the **👤 My Profile** button in the header

#### 2.1 Personal Tab
- Enter your **Age** (important for age-specific advice)
- Select **Gender**
- Choose your **Blood Type**
- Enter **Phone Number**

#### 2.2 Health Tab
- Enter **Height (cm)** - e.g., 170
- Enter **Weight (kg)** - e.g., 65
- Add **Allergies** - Click the input field and press Enter
  - Examples: Penicillin, Dairy, Shellfish, Peanuts
- Add **Chronic Conditions** - Click the input field and press Enter
  - Examples: Diabetes, Hypertension, Asthma, Arthritis

#### 2.3 Medical History Tab
- **Past Surgeries** - Add surgical procedures you've had
- **Vaccinations** - Add vaccines received
- **Past Treatments** - Add treatments you've undergone
- **Family History** - Add hereditary conditions

#### 2.4 BMI Tab
- Automatically calculated from height & weight
- Shows your BMI category (Underweight, Normal, Overweight, Obese)
- Provides healthy weight range

#### 2.5 Preferences Tab
- Select your **Language**
- Toggle **Push Notifications**
- Toggle **Email Reminders**
- Choose **Reminder Frequency** (Daily, Weekly, Monthly)

### Step 3: Save Changes
Click **💾 Save Changes** button to save all updates

---

## 🎯 Why Complete Your Profile?

### ✅ Personalized Responses
The chatbot uses your profile to give better advice:
- **Age-aware**: Gets age-specific health recommendations
- **Allergy-safe**: Avoids suggesting medications you're allergic to
- **Condition-aware**: Tailors advice to your health conditions
- **Medication-aware**: Checks for drug interactions

### ✅ Safety
- Warns about medication interactions
- Flags age-specific concerns
- Alerts if conditions need special care

### ✅ Better Health Management
- Tracks your health metrics
- Stores medical history
- Monitors health trends

---

## 💊 Managing Medications

### Add Current Medication
1. Go to **🩺 Health Tab**
2. Look for "Current Medications" section
3. Click the input field and enter medication name
4. Click **➕** button
5. Save changes

**Example**: "Aspirin 500mg twice daily"

### Remove Medication
1. Click the ✕ on the medication tag
2. Save changes

### Why This Matters
- Bot checks for medication interactions
- Warns if new suggestions conflict with current meds
- Helps doctors understand your medical situation

---

## 🏥 Medical History Management

### Adding Medical History
Each history type (Surgeries, Vaccinations, Treatments, Family History) works the same way:

1. Go to **📋 Medical History Tab**
2. Find the section (e.g., "🏥 Past Surgeries")
3. Enter details in the input field
4. Press Enter or click ➕ button
5. Save changes

### Examples

**Past Surgeries:**
- Appendectomy (2020)
- Knee ACL repair (2018)

**Vaccinations:**
- COVID-19 (2024)
- Polio (childhood)
- Yellow Fever (2023)

**Past Treatments:**
- Chemotherapy (2019-2020)
- Physical Therapy (2023)
- Orthodontics (2015-2018)

**Family History:**
- Mother: Diabetes
- Father: Hypertension
- Grandmother: Breast Cancer

---

## 🔄 How Personalization Works

### During Chat
1. When you send a message, the bot reads your profile
2. It learns:
   - Your age and health status
   - Your allergies and conditions
   - Your current medications
   - Your medical history
   - Your preferences

3. It tailors responses to be:
   - Safe (avoiding allergies/interactions)
   - Relevant (matching your conditions)
   - Appropriate (for your age group)
   - Informative (using your medical history)

### Example Conversation

**You (Age 35, Diabetic, Allergic to Penicillin):**
"I have a fever and sore throat"

**Bot Response:**
"Based on your profile:
- ⚠️ Avoid Penicillin (allergy detected)
- For diabetes: Monitor blood sugar as fever affects glucose
- Consider: Safe antibiotics like Azithromycin
- Note: Stay hydrated, rest is important
- When to see a doctor: Fever >39°C or worsens"

---

## 📊 Profile Data Privacy

✅ **Your data is stored securely in Firebase**
✅ **Only you can see your profile**
✅ **Only the bot uses your data for personalization**
✅ **Doctors can't access without permission**
✅ **Data is encrypted in transit and at rest**

---

## 🔑 Profile Tips

### Do's ✅
- Keep allergies updated
- Update chronic conditions if they change
- Add new medications when started
- Update weight for accurate BMI
- Set preferences to your liking

### Don'ts ❌
- Don't use nicknames for conditions (use formal names)
- Don't skip allergy information
- Don't forget to save changes
- Don't share your login credentials
- Don't bypass drug interaction warnings

---

## 🆘 Troubleshooting

### Profile Won't Save
1. Check internet connection
2. Make sure X-User-ID header is sent
3. Check browser console for errors
4. Try refreshing and retrying

### Changes Disappeared
1. Profile data cached in Firebase
2. Refresh page with Ctrl+F5 (hard refresh)
3. Check if you clicked "Save Changes"

### Chat Not Using Profile
1. Make sure profile is complete
2. Log out and log back in
3. Check that user_id is sent with chat message
4. Wait for next message (first message may not be personalized)

### Medication Interaction Warnings Not Showing
1. Ensure medications are properly added to profile
2. Medicine names must match database (case-insensitive)
3. Check bot's medical knowledge base

---

## 📱 Mobile Considerations

- All features work on mobile
- Swipe to edit/save buttons
- Profile tabs stack vertically
- Medical history tags wrap automatically

---

## 🚀 Next Steps

1. **Complete your profile now** (10-15 minutes)
2. **Start chatting** with personalized responses
3. **Update regularly** as health status changes
4. **Check health summary** in preferences page
5. **Share with doctors** when relevant

---

## 💬 Sample Profile for Testing

If you want to test quickly, use this sample:

**Personal:**
- Age: 35
- Gender: Female
- Blood Type: A+
- Phone: 9876543210

**Health:**
- Height: 165 cm
- Weight: 60 kg
- Allergies: Penicillin, Shellfish
- Conditions: Diabetes, Asthma

**Medical History:**
- Surgeries: Appendectomy (2015)
- Vaccinations: COVID-19, Polio
- Treatments: Insulin therapy
- Family: Mother - Diabetes, Father - Heart Disease

**Preferences:**
- Language: English
- Notifications: On
- Reminders: Daily

---

**Happy Health Tracking! 🏥💪**
