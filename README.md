# AI-Powered Interview Prep Generator 🚀

**Automate your interview preparation with free, local AI**

Generate personalized interview prep materials automatically when you update a job status in Notion. Powered by Ollama (100% free, runs locally).

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Ollama](https://img.shields.io/badge/Ollama-Llama3-green.svg)](https://ollama.com/)

---

## 📋 What It Does

When you change a job's status to "Interview" in your Notion database, this system automatically:

1. **Fetches** job details (role, company, job description)
2. **Generates** personalized prep materials using Ollama (local AI):
   - 10 likely interview questions
   - 5 STAR method responses
   - Key talking points & achievements
   - Company research notes
   - Technical preparation guidance
3. **Creates** a professional PDF document (5-7 pages)
4. **Uploads** it back to your Notion database

---

## 🎯 Features

- ✅ **Production Ready** - Error handling, fallbacks, logging
- ✅ **Easy Setup** - 10 minutes to fully working
- ✅ **Automated** - n8n workflow for zero manual work
- ✅ **Professional Output** - Beautiful PDF with proper formatting

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- 8GB RAM (for running Ollama)
- Notion account with a job tracker database

### Installation (5 minutes)

#### 1. Install Ollama

**macOS/Linux:**

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Windows:**
Download from [https://ollama.com/download](https://ollama.com/download)

#### 2. Download Model

```bash
ollama pull llama3
```

This downloads ~4.7GB (one-time, takes 5-10 minutes)

#### 3. Clone This Repository

```bash
git clone https://github.com/yourusername/interview-prep-generator.git
cd interview-prep-generator
```

#### 4. Install Python Dependencies

```bash
pip install -r requirements_ollama.txt
```

#### 5. Run It!

```bash
# Make sure Ollama is running
ollama serve

# Generate interview prep
python interview_prep_generator_ollama.py
```

That's it! Check the generated PDF in your current directory.

---

## 📖 Usage

### Standalone Mode (Simplest)

Run the script whenever you need interview prep:

```bash
python interview_prep_generator_ollama.py
```

**Customization:**

Edit the `fetch_job_details()` method to:

- Connect to real Notion API
- Read from a file
- Pass as command-line arguments

### Automated Mode (n8n)

For full automation with Notion integration:

1. **Start Ollama:**

   ```bash
   ollama serve
   ```

2. **Start n8n:**

   ```bash
   docker-compose up -d
   ```

3. **Import workflow:**
   - Open http://localhost:5678
   - Import `n8n_workflow.json`
   - Configure Notion credentials
   - Activate workflow

4. **Done!** Now it runs automatically when you change job status.

See [n8n Setup Guide](#n8n-setup) below for detailed instructions.

---

## 🎨 Sample Output

The generated PDF includes:

### 📄 Page 1: Overview

- Job details table
- 10 likely interview questions

### 📄 Page 2: Detailed Responses

- 5 STAR method answers
- Drawn from your background
- Tailored to the specific role

### 📄 Page 3: Talking Points

- Why you're a great fit (5-6 points)
- Your key achievements
- Questions to ask the interviewer

### 📄 Page 4: Company Research

- About the company
- Recent news & developments
- Culture insights
- Key values

### 📄 Page 5: Technical Prep

- Key concepts to review
- Potential technical challenges
- Technologies to brush up on

---

## 🔧 Configuration

### Change AI Model

Edit `interview_prep_generator_ollama.py`:

```python
generator = OllamaInterviewPrepGenerator(
    ollama_url="http://localhost:11434",
    model="mistral"  # Options: llama3, llama3.1, mistral, phi3
)
```

**Model Recommendations:**

- **llama3** (default) - Best quality, 4.7GB
- **mistral** - Faster responses, 4.1GB
- **phi3** - Smallest/fastest, 2.3GB

### Customize Output

Modify the prompt in `generate_interview_prep()` method to:

- Request different sections
- Change response format
- Add industry-specific questions
- Adjust tone/style

### Connect to Notion API

Replace `fetch_job_details()` with real Notion API calls:

```python
from notion_client import Client

def fetch_job_details(self, job_id):
    notion = Client(auth=os.environ["NOTION_TOKEN"])
    page = notion.pages.retrieve(job_id)
    # Extract and return job details
    return {...}
```

---

## 🤖 n8n Setup

### Complete Automation with n8n

**What you get:**

- Automatic trigger when Notion status changes
- Zero manual intervention
- PDF uploaded back to Notion
- Optional Slack/email notifications

### Setup Steps:

#### 1. Start n8n

```bash
docker-compose up -d
```

Access at: http://localhost:5678

#### 2. Create Notion Integration

1. Go to [https://www.notion.so/my-integrations](https://www.notion.so/my-integrations)
2. Click "New integration"
3. Name it "Interview Prep Bot"
4. Copy the integration token (starts with `secret_`)

#### 3. Connect Integration to Database

1. Open your Notion job tracker
2. Click "..." → "Connections" → "Connect to"
3. Select "Interview Prep Bot"

#### 4. Import Workflow

1. In n8n: Workflows → Import from File
2. Select `n8n_workflow.json`
3. Save the workflow

#### 5. Configure Credentials

**Notion Trigger Node:**

- Add credential with your integration token
- Select your database
- Trigger Field: `Status`
- Trigger Value: `Interview`

**Ollama Node:**

- URL: `http://localhost:11434/api/generate`
- **Windows Docker:** Use `http://host.docker.internal:11434/api/generate`

#### 6. Enable Tunnel (for webhooks)

Edit `docker-compose.yml`:

```yaml
environment:
  - WEBHOOK_TUNNEL=true
```

Restart:

```bash
docker-compose down && docker-compose up -d
```

#### 7. Activate Workflow

Toggle "Inactive" to "Active" (green)

#### 8. Test It!

1. Go to your Notion database
2. Change a job status to "Interview"
3. Wait 60 seconds
4. Check n8n Executions
5. PDF should appear in Notion!

### Troubleshooting n8n

**Workflow not triggering?**

- Check workflow is Active (green toggle)
- Verify tunnel is enabled
- Check n8n logs: `docker-compose logs -f n8n`

**Ollama connection error?**

- Windows Docker: Use `host.docker.internal` instead of `localhost`
- Mac/Linux: `localhost` should work
- Make sure Ollama is running: `ollama serve`

**PDF not generating?**

- For now, skip the PDF server node
- Run the Python script manually for PDF generation
- Or set up Flask PDF server (see [Advanced Setup](#advanced-setup))

---

## 🛠️ Advanced Setup

### Flask PDF Server (Optional)

For full n8n automation with PDF generation:

**Create `pdf_server.py`:**

```python
from flask import Flask, request, jsonify
from interview_prep_generator_ollama import OllamaInterviewPrepGenerator
import os

app = Flask(__name__)
generator = OllamaInterviewPrepGenerator()

@app.route('/generate-pdf', methods=['POST'])
def generate_pdf():
    data = request.json
    output_path = generator.create_pdf_report(
        job_details=data['job_details'],
        prep_content=data['prep_content'],
        output_path=f"./pdfs/{data['filename']}"
    )
    return jsonify({'pdf_url': output_path, 'success': True})

if __name__ == '__main__':
    os.makedirs('./pdfs', exist_ok=True)
    app.run(port=5000)
```

**Start the server:**

```bash
pip install flask
python pdf_server.py
```

**Update n8n workflow:**

- Node 7 URL: `http://host.docker.internal:5000/generate-pdf` (Windows)
- Node 7 URL: `http://localhost:5000/generate-pdf` (Mac/Linux)

---

## 🐛 Troubleshooting

### "Cannot connect to Ollama"

**Solution:**

```bash
# Start Ollama
ollama serve

# Verify it's running
curl http://localhost:11434/api/tags
```

### "Model not found"

**Solution:**

```bash
# Download the model
ollama pull llama3

# Check it's there
ollama list
```

### "Slow generation (>2 minutes)"

**Solutions:**

1. Use smaller model: `ollama pull phi3`
2. First run is always slower (model loads)
3. Close other apps to free RAM

### "PDF generation error"

**Check:**

1. Output directory exists and is writable
2. ReportLab is installed: `pip list | grep reportlab`
3. No file permission issues

### "n8n workflow not triggering"

**Check:**

1. Workflow is Active (green toggle)
2. Tunnel is enabled (`WEBHOOK_TUNNEL=true`)
3. Notion integration connected to database
4. Check executions history for errors

---

## 📊 Performance

**First Run:**

- Model download: 5-10 minutes (one-time)
- Generation: 60-90 seconds
- PDF creation: 2-3 seconds

**Subsequent Runs:**

- Generation: 30-45 seconds
- PDF creation: 2-3 seconds

**Total:** ~45-60 seconds per interview prep

**System Requirements:**

- RAM: 8GB minimum (16GB recommended)
- Disk: 10GB free space
- CPU: Any modern processor
- GPU: Optional (speeds up generation)

---

## 🎯 Use Cases

### Job Seekers

- Automate interview prep for multiple applications
- Save 2-3 hours per interview
- Generate unlimited preps for free

### Career Coaches

- Help clients prepare for interviews
- Generate personalized materials at scale
- Complete client privacy (local processing)

### Recruiters

- Help candidates prepare for interviews
- Improve candidate experience
- Reduce no-show rates

### Students

- Practice interview skills
- Learn STAR method responses
- Free alternative to paid services

---

## 🙏 Acknowledgments

- **Ollama** - For making local LLMs accessible
- **Llama 3** - Meta's excellent open-source model
- **n8n** - Open-source workflow automation
- **ReportLab** - Python PDF generation library
- **Notion** - Amazing productivity tool

---

## 📚 Additional Resources

- [Ollama Documentation](https://github.com/ollama/ollama)
- [n8n Documentation](https://docs.n8n.io)
- [Notion API Docs](https://developers.notion.com)
- [ReportLab User Guide](https://www.reportlab.com/docs/reportlab-userguide.pdf)
