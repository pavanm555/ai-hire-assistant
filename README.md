# AI Hire Assistant 🤖📄

An AI-powered hiring automation tool that streamlines the recruitment process by automatically downloading resumes from Gmail, analyzing them against job descriptions using Azure OpenAI, and sending personalized emails to candidates.

## ✨ Features

- **📥 Resume Download**: Automatically fetches PDF resumes from Gmail inbox
- **🔍 AI-Powered Analysis**: Uses Azure OpenAI to evaluate resumes against job descriptions
- **📊 ATS Scoring**: Calculates percentage match based on skills, experience, education, and keywords
- **📧 Automated Emails**: Sends acceptance/rejection emails to candidates
- **🔎 Email Search**: Search your Gmail inbox using natural language

## 🏗️ Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   Gmail Inbox   │ ──▶ │  Resume Analyzer │ ──▶ │  Email Sender   │
│  (PDF Resumes)  │     │  (Azure OpenAI)  │     │  (Gmail API)    │
└─────────────────┘     └──────────────────┘     └─────────────────┘
         │                       │                        │
         ▼                       ▼                        ▼
   Download PDFs          Generate ATS Score      Send Notifications
```

## 📋 Prerequisites

- Python 3.8+
- Azure OpenAI account with API access
- Gmail account with:
  - Gmail API enabled (for sending emails)
  - App Password configured (for downloading attachments)

## 🚀 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/ai-hire-assistant.git
   cd ai-hire-assistant
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

4. **Set up Gmail API credentials**
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project
   - Enable the Gmail API
   - Create OAuth 2.0 credentials
   - Download as `credentials.json` and place in project root

5. **Configure Azure OpenAI**
   - Update the Azure OpenAI settings in your `.env` file

## 🎯 Usage

1. **Start the application**
   ```bash
   streamlit run app.py
   ```

2. **Follow the workflow**:
   - Enter your Gmail credentials
   - Provide the job description
   - Click "Download Resumes" to fetch PDFs from your inbox
   - Click "Process Resumes" to analyze against job description
   - Click "Send Emails" to notify candidates

## 📁 Project Structure

```
ai-hire-assistant/
├── app.py                    # Main Streamlit application
├── resume_analyzer.py        # Resume parsing and AI analysis
├── email_service.py          # Email sending via Gmail API
├── attachment_downloader.py  # Gmail IMAP attachment download
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variables template
├── .gitignore                # Git ignore rules
└── README.md                 # This file
```

## ⚙️ Configuration

### ATS Scoring Criteria

| Criteria | Weight |
|----------|--------|
| Skills Match | 40% |
| Experience Match | 30% |
| Education & Certifications | 15% |
| Keywords & Phrases | 10% |
| Additional Criteria | 5% |

### Email Thresholds

- **≥ 85% match**: Candidate is shortlisted
- **< 85% match**: Candidate is rejected

## 🔒 Security Notes

- Never commit `credentials.json` or `token.json`
- Use Gmail App Passwords instead of regular passwords
- Keep your Azure API keys secure
- The `.gitignore` is configured to exclude sensitive files

## 📝 License

MIT License

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

