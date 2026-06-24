# 📧 Cold Email Personalizer

A lightweight **FastAPI** application that helps job seekers generate personalized cold emails for recruiters.

Simply paste your **LinkedIn profile or resume summary**, enter the **target job role**, and the application uses AI to create a tailored cold email that highlights relevant skills and experience.

## ✨ Features

* 🤖 AI-powered cold email generation
* 💼 Supports LinkedIn profiles or resume summaries as input
* 🎯 Generates role-specific and personalized outreach emails
* ⚡ Built with FastAPI for a fast and responsive experience
* 🔄 Returns a deterministic demo email when an API key is not configured, allowing the application to remain fully usable for testing

## 🛠️ Tech Stack

* Python
* FastAPI
* Uvicorn
* OpenAI API

## 🚀 Getting Started

### 1. Clone the repository

```powershell
git clone <repository-url>
cd cold-email-personalizer
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
```

### 3. Activate the virtual environment

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
pip install -r requirements.txt
```

### 5. Configure environment variables

```powershell
Copy-Item .env.example .env
```

Open the `.env` file and add your OpenAI API key:

```text
OPENAI_API_KEY=your_api_key_here
```

## ▶️ Run the Application

Start the development server:

```powershell
uvicorn app.main:app --reload
```

The application will be available at:

```
http://127.0.0.1:8000
```

## 📂 Project Overview

The application accepts:

* **Profile:** LinkedIn profile or resume summary
* **Target Role:** Desired job position

It then generates a personalized cold email suitable for reaching out to recruiters or hiring managers.

## 🔒 Demo Mode

If `OPENAI_API_KEY` is not configured, the application automatically returns a deterministic demo email, ensuring the interface remains functional for development and demonstration purposes.

## 🌱 Future Improvements

* Support multiple email tones (formal, friendly, concise)
* Save and manage generated emails
* Export emails as PDF or text files
* One-click copy and share functionality

## 📄 License

This project is intended for educational and portfolio purposes.
