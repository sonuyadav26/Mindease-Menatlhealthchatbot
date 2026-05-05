# 🧠 MindEase – Mental Health Chatbot

MindEase is a simple mental health chatbot built using Python and Streamlit.  
It allows users to share how they feel, and the system responds with supportive messages based on detected emotions.

The chatbot works locally and uses a JSON dataset along with keyword-based emotion detection to generate responses.

---

## 🚀 Features

- 💬 Real-time chat interface  
- 😊 Emotion detection (anxious, sad, stressed, angry, happy, neutral)  
- 📊 Mood dashboard with stress level  
- 🌬️ Breathing exercise feature  
- ✨ Personalized suggestions based on mood  
- 🔒 Runs locally (no external APIs, full privacy)  

---

## 🛠️ Tech Stack

- Python  
- Streamlit  
- JSON (dataset)  
- Basic NLP (keyword matching)

---

## 📂 Project Structure
Mindease/
│── app.py
│── MentalHealthChatbotDataset.json
│── README.md


---

## ⚙️ How It Works

- The user enters a message in the chat  
- The system detects emotion using keyword matching  
- A suitable response is selected from predefined responses or dataset  
- Mood is updated and shown in dashboard  

---

## ▶️ How to Run

1. Clone the repository  
```bash
git clone https://github.com/sonuyadav26/Mindease-Chatbot.git

cd Mindease-Chatbot
pip install streamlit
streamlit run app.py

👨‍💻 Author

Sonu Yadav