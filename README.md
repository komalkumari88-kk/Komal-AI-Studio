# 🦜 Learnova — AI Voice & Text Tutor

Learnova is a beginner-friendly AI tutor built with **Streamlit**, **LangGraph**, **LangChain + Groq**, **Whisper**, and **gTTS**.  
You can ask questions by speaking or typing, get a simple written explanation, listen to the spoken answer, and view the live architecture & sequence diagrams in the second tab.

---

## ✨ Features

- **🎓 Ask Learnova Tab**
  - **Voice Input:** Record your question in the browser (`streamlit-mic-recorder`) and transcribe it with Groq `whisper-large-v3-turbo`.
  - **Text Input:** Edit the transcribed question or type a question directly.
  - **AI Explanation:** Powered by a LangGraph `StateGraph` (`START -> generate_answer -> END`) using `ChatGroq` (`openai/gpt-oss-120b`).
  - **Audio Playback:** Converts the written answer to speech using `gTTS`.
- **⚙️ How It Works & Workflow Tab**
  - Visualizes the **LangGraph Workflow**, **Sequence Diagram**, and step-by-step execution flow on a clean white interface.
- **☀️ Pure White Light Theme**
  - Configured via `.streamlit/config.toml` and page CSS so the UI always renders cleanly in white/light mode.

---

## 🚀 Quick Start (Windows)

### 1. Add your Groq API Key
Make sure `04 LangChain\.env` contains your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key_here
```

### 2. Setup & Run (One-Click)
- **First-time setup (optional):** Double-click `setup.bat` to create `.venv` and install all dependencies from `requirements.txt`.
- **Run the app:** Double-click **`run.bat`**.
  - If `.venv` or any package is missing, `run.bat` automatically runs `setup.bat` first.
  - Streamlit starts and **automatically opens Learnova in your default web browser** (`http://localhost:8501`).

---

## 🛠️ Manual Commands (Optional)

If you prefer running from a terminal inside `04 LangChain`:

```powershell
# Create virtual environment and install dependencies
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Run the Streamlit web app (opens browser automatically)
.\.venv\Scripts\python.exe -m streamlit run app.py --server.headless false

# Or run the terminal CLI version
.\.venv\Scripts\python.exe main.py
```

---

## 📁 Project Files

| File | Purpose |
| :--- | :--- |
| `app.py` | Main Streamlit web app with **Ask Learnova** and **How It Works & Workflow** tabs |
| `main.py` | Terminal-based Rich CLI version of Learnova |
| `setup.bat` | Windows batch script to create `.venv` and install `requirements.txt` |
| `run.bat` | Windows batch script to auto-setup (if needed) and launch Streamlit in the browser |
| `requirements.txt` | Python package dependencies |
| `.streamlit/config.toml` | Forces the pure white light theme for Streamlit |
| `.env` | Stores `GROQ_API_KEY` |
