# 🦜 Learnova – AI Voice & Text Tutor

### An Intelligent AI-Powered Learning Assistant Using LangGraph, LangChain, Groq, Whisper, and gTTS

\<p align="center">   \<b>Learn Smarter. Speak Naturally. Understand Everything.\</b> \</p>

---

## 📌 1. Project Overview

**Learnova** is an AI-powered voice and text-based learning assistant designed to make technical learning easier, faster, and more interactive.

The application allows users to ask questions using either voice input or text input. It processes the question using AI, generates a beginner-friendly explanation, and converts the written response into natural-sounding speech.

The system combines modern Generative AI technologies, including LangGraph, LangChain, Groq LLMs, Whisper Speech-to-Text, and Google Text-to-Speech (gTTS).

Unlike traditional learning platforms, Learnova provides an interactive learning experience where users can speak naturally, ask questions, understand complex topics through simple explanations, and listen to AI-generated responses.

It also includes a dedicated workflow visualization section that explains how the AI system processes user requests.

**The main objective is to create a simple, accessible, and intelligent AI tutor that helps beginners understand technical concepts without unnecessary complexity.**

---

## 🎯 2. Project Objectives

The primary objectives of this project are:

- Build an interactive AI-powered learning assistant.
- Enable users to ask questions through voice and text.
- Convert speech into text using Whisper.
- Generate beginner-friendly answers using Large Language Models.
- Implement AI workflows using LangGraph.
- Integrate LangChain with Groq for LLM-powered responses.
- Convert AI-generated text into speech using gTTS.
- Visualize the internal architecture and execution workflow.
- Understand how different AI technologies work together in a real-world application.

---

## ✨ 3. Key Features

### 🎓 3.1 Ask Learnova – AI Tutor

The main learning interface allows users to interact with the AI tutor.

**Features:**

- Ask questions using natural language.
- Enter questions manually through text input.
- Receive simple and understandable explanations.
- Generate responses using Groq-powered LLMs.
- Process requests through a LangGraph workflow.

### 🎙️ 3.2 Voice Input – Speech-to-Text

Learnova supports voice-based interaction.

**How it works:**

- Users record questions through their browser.
- The application captures audio using `streamlit-mic-recorder`.
- Audio is transcribed using Groq Whisper `whisper-large-v3-turbo`.
- The transcribed text becomes the input for the AI tutor.

**Benefits:**

- Hands-free interaction.
- Natural communication.
- Easier learning for users who prefer speaking.

### 🧠 3.3 AI-Powered Explanation

The application uses LangChain and LangGraph to generate intelligent answers.

**Technologies:**

- LangChain
- LangGraph
- ChatGroq
- Groq LLM: `openai/gpt-oss-120b`

The LangGraph workflow manages the answer-generation process:

`START → generate_answer → END`

The generated response is designed to explain concepts in a beginner-friendly manner.

### 🔊 3.4 Neural Voice and Audio Playback

Learnova converts AI-generated text into spoken audio using Google Text-to-Speech (gTTS).

**Features:**

- Converts written explanations into speech.
- Allows users to listen to AI-generated answers.
- Supports configured speech settings.
- Makes learning more interactive.

### ⚙️ 3.5 How It Works & Workflow

A dedicated section explains the application's internal execution.

It includes:

- LangGraph workflow visualization.
- Sequence diagram.
- Step-by-step execution flow.
- Visual explanation of how components communicate.

### ☀️ 3.6 Pure White Light Theme

The application uses a clean white interface.

The theme is configured through:

- `.streamlit/config.toml`
- Custom page CSS.

The objective is to provide a clean, readable, and distraction-free learning environment.

---

## 🏗️ 4. System Architecture

Learnova follows a voice/text-to-AI-response architecture.

### High-Level Architecture

```text
                USER
                  |
          -----------------
          |               |
       Voice Input     Text Input
          |               |
          v               |
    Streamlit Mic         |
       Recorder           |
          |               |
          v               |
      Audio Data          |
          |               |
          v               |
    Groq Whisper           |
   Speech-to-Text          |
          |               |
          v               v
       Transcribed / User Question
                  |
                  v
             LangChain
                  |
                  v
             LangGraph
                  |
                  v
             ChatGroq
                  |
                  v
          AI Answer Generation
                  |
          -----------------
          |               |
          v               v
      Text Output     gTTS Audio
                          |
                          v
                    Audio Playback
```

### Architecture Explanation

**1. User Interface**

Streamlit provides the interactive interface for users.

**2. Voice Processing**

The browser records the user's voice and sends audio for transcription.

**3. Speech Recognition**

Groq Whisper converts the recorded audio into text.

**4. LLM Integration**

LangChain integrates the application with the Groq language model.

**5. Workflow Orchestration**

LangGraph manages the answer-generation workflow using a StateGraph.

**6. Response Generation**

The language model generates a beginner-friendly explanation.

**7. Speech Generation**

gTTS converts the generated text into spoken audio.

**8. Final Output**

The user receives both written and spoken answers.

---

## 🔄 5. End-to-End Execution Workflow

The complete execution process is described below.

| Step | Component | Responsibility                  |
| ---- | --------- | ------------------------------- |
| 1    | User      | Enters or speaks a question     |
| 2    | Streamlit | Captures user input             |
| 3    | Whisper   | Converts audio into text        |
| 4    | LangChain | Integrates the LLM              |
| 5    | LangGraph | Controls workflow execution     |
| 6    | ChatGroq  | Generates the answer            |
| 7    | gTTS      | Converts text into speech       |
| 8    | Streamlit | Displays and plays the response |

### Workflow Summary

User Input → Input Processing → AI Workflow → Answer Generation → Text-to-Speech → Final Response.

---

## 🛠️ 6. Technology Stack

| Technology               | Purpose                                  |
| ------------------------ | ---------------------------------------- |
| Python                   | Core application development             |
| Streamlit                | Interactive web application              |
| LangChain                | LLM integration                          |
| LangGraph                | AI workflow orchestration                |
| Groq API                 | Fast LLM and speech-processing inference |
| GPT-OSS-120B             | AI answer generation                     |
| Whisper Large V3 Turbo   | Speech recognition                       |
| gTTS                     | Text-to-speech conversion                |
| streamlit-mic-recorder   | Browser-based audio recording            |
| Graphviz / Diagram tools | Workflow visualization, if used          |
| HTML and CSS             | Interface customization                  |
| Git                      | Version control                          |
| GitHub                   | Project hosting and collaboration        |

---

## 📂 7. Project Structure

```text
Learnova/
│
├── app.py
│   └── Main Streamlit application
│
├── main.py
│   └── Terminal-based Rich CLI application
│
├── requirements.txt
│   └── Python dependencies
│
├── setup.bat
│   └── Automated environment setup
│
├── run.bat
│   └── Automated application launcher
│
├── .env
│   └── Private environment variables
│
├── .env.example
│   └── Example environment configuration
│
├── .gitignore
│   └── Files excluded from Git
│
├── .streamlit/
│   └── config.toml
│       └── Streamlit theme configuration
│
└── README.md
    └── Project documentation
```

---

## ⚙️ 8. Installation and Setup

### Prerequisites

Before running the application, ensure that you have:

- Python 3.10 or a compatible supported version.
- Git installed.
- VS Code or another Python IDE.
- A Groq API key.
- Internet connectivity.
- A working microphone for voice input.

### Step 1: Clone the Repository

```bash
git clone https://github.com/komalkumari88-kk/Komal-AI-Studio.git
```

### Step 2: Navigate to the Project Directory

```bash
cd Komal-AI-Studio
```

Navigate into the directory containing the Learnova application if it is inside a subfolder.

### Step 3: Create a Virtual Environment

```powershell
python -m venv .venv
```

### Step 4: Activate the Virtual Environment

```powershell
.venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure the Groq API Key

Create a `.env` file in the application directory.

Add:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Replace the placeholder with your actual API key.

Never upload your real `.env` file to GitHub.

### Step 7: Run the Application

```bash
streamlit run app.py
```

The application will start locally and display a browser URL, normally:

```text
http://localhost:8501
```

---

## 🖥️ 9. One-Click Execution on Windows

Learnova also provides automated Windows batch files.

### setup.bat

Responsible for:

- Creating the virtual environment.
- Installing required dependencies.
- Preparing the application environment.

### run.bat

Responsible for:

- Checking whether the virtual environment exists.
- Running setup when necessary.
- Starting the Streamlit application.
- Opening the application in the default browser.

**To run:**

1. Open the project folder.
2. Double-click `setup.bat` for the first-time setup if needed.
3. Double-click `run.bat`.
4. Wait for Streamlit to start.
5. Open Learnova in your browser.

---

## 🔐 10. Security and Environment Configuration

Security is important when developing AI-powered applications.

Best practices:

- Store API keys in environment variables.
- Never upload `.env` files.
- Include `.env.example` without real secrets.
- Add `.venv/` to `.gitignore`.
- Avoid exposing private credentials.
- Keep API keys secure.

---

## 🎯 11. Real-World Applications

Learnova can be useful in several learning scenarios.

**Students:** Ask academic and technical questions using voice or text.

**Beginners:** Understand complex technical concepts through simple explanations.

**Self-Learners:** Learn new technologies through interactive conversations.

**Developers:** Explore how LangChain, LangGraph, LLMs, and speech technologies work together.

**Accessibility:** Provide an additional audio-based learning option.

---

## 📚 12. Learning Outcomes

Through this project, I gained practical exposure to:

- Developing interactive applications using Streamlit.
- Integrating Groq API with Python.
- Working with Large Language Models.
- Understanding LangChain architecture.
- Implementing LangGraph StateGraph workflows.
- Understanding speech-to-text processing.
- Integrating Whisper for voice recognition.
- Implementing text-to-speech using gTTS.
- Designing AI-powered user experiences.
- Visualizing AI execution workflows.
- Managing Python dependencies and virtual environments.
- Building and documenting practical Generative AI applications.

---

## 🚀 13. Future Enhancements

Potential improvements include:

- Multi-document question answering.
- PDF-based RAG integration.
- Conversation history and memory.
- Multiple language support.
- Advanced AI agent collaboration.
- Personalized learning paths.
- Interactive quizzes and flashcards.
- Improved voice interaction.
- User authentication.
- Cloud deployment.
- Learning progress tracking.

---

## 🏁 14. Conclusion

Learnova demonstrates how Generative AI, speech recognition, text-to-speech, and workflow orchestration can be combined to create an interactive learning assistant.

By integrating Streamlit, LangChain, LangGraph, Groq, Whisper, and gTTS, the application provides a practical example of building AI-powered educational software.

The project represents hands-on experience in Python development, LLM integration, AI workflow orchestration, and voice-based human-computer interaction.

---

## 👩‍💻 15. Author

**Komal**

Aspiring AI/ML Engineer | Python Backend Developer | Generative AI Enthusiast

**Technical Interests:**

- Artificial Intelligence
- Generative AI
- Agentic AI
- Python Development
- LangChain and LangGraph
- Retrieval-Augmented Generation
- Large Language Models
- AI Application Development

**GitHub:** [https://github.com/komalkumari88-kk](https://github.com/komalkumari88-kk)

---

## ⭐ Support

If you find this project useful, please consider giving the repository a star!

Thank you for exploring Learnova – AI Voice & Text Tutor.

