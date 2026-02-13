"""
Interview Prep Generator - AI-Powered Job Interview Assistant
"""

import os
import json
from datetime import datetime
import requests

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib import colors

class OllamaInterviewPrepGenerator:
    def __init__(self, ollama_url="http://localhost:11434", model="llama3"):
        self.ollama_url = ollama_url
        self.model = model
        self.check_ollama_connection()
    
    def check_ollama_connection(self):
        try:
            response = requests.get(f"{self.ollama_url}/api/tags")
            if response.status_code == 200:
                models = response.json().get('models', [])
                model_names = [m['name'].split(':')[0] for m in models]
                
                if self.model in model_names or f"{self.model}:latest" in [m['name'] for m in models]:
                    print(f"Connected to Ollama - Using model: {self.model}")
                else:
                    print(f"Model {self.model} not found. Available models: {', '.join(model_names)}")
                    print(f"To download: ollama pull {self.model}")
            else:
                print("Ollama API responded but with unexpected status")
        except requests.exceptions.ConnectionError:
            print("Cannot connect to Ollama!")
            print("Make sure Ollama is running:")
            print("   1. Install: curl -fsSL https://ollama.com/install.sh | sh")
            print("   2. Start: ollama serve")
            print("   3. Or just: ollama run llama3")
            raise Exception("Ollama not running. Please start Ollama first.")
        except Exception as e:
            print(f"Error checking Ollama: {e}")
            raise
    
    def call_ollama(self, prompt, system_prompt="", max_tokens=4000):
        url = f"{self.ollama_url}/api/generate"
        
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"
        
        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "num_predict": max_tokens
            }
        }
        
        try:
            print(f"Calling Ollama ({self.model})...")
            response = requests.post(url, json=payload, timeout=180)
            response.raise_for_status()
            
            result = response.json()
            return result.get('response', '')
        except requests.exceptions.Timeout:
            print("Request timed out. Ollama might be slow on first run (downloading model).")
            raise
        except Exception as e:
            print(f"Error calling Ollama: {e}")
            raise
    
    def fetch_job_details(self, job_id):
        mock_jobs = {
            "job_001": {
                "role": "AI/ML Engineer",
                "company": "Wealthsimple",
                "location": "Toronto, ON",
                "date_applied": "2026-01-15",
                "status": "Interview",
                "job_description": """
We're looking for an AI/ML Engineer to build the rails and workflows that accelerate the future of AI. 
This role is part engineering, part AI workflow automation.

Responsibilities:
- Design and implement AI-powered automation workflows
- Build integrations between AI models and business applications
- Optimize LLM prompts and chains for production use
- Create tooling to monitor and improve AI system performance
- Collaborate with product teams to identify automation opportunities

Requirements:
- 3+ years of software engineering experience
- Strong Python programming skills
- Experience with LLM APIs (OpenAI, Anthropic, etc.)
- Familiarity with workflow automation tools (n8n, Zapier, Make)
- Understanding of prompt engineering and RAG patterns
- API integration experience

Nice to have:
- Experience with vector databases
- Knowledge of LangChain or similar frameworks
- Background in fintech or financial services
                """,
                "resume_summary": """
Senior Software Engineer with 4 years of experience building production ML systems.
Strong background in Python, API development, and cloud infrastructure.
Previous experience: Built recommendation engine at TechCorp, implemented automated 
data pipelines, contributed to open-source ML tools. Skills: Python, PyTorch, 
FastAPI, Docker, AWS, prompt engineering, REST APIs.
                """
            }
        }
        
        return mock_jobs.get(job_id, None)
    
    def generate_interview_prep(self, job_details):
        system_prompt = "You are an expert career coach helping someone prepare for a job interview. You provide detailed, personalized interview preparation materials."
        
        prompt = f"""Generate comprehensive interview preparation materials for the following position:

Role: {job_details['role']}
Company: {job_details['company']}
Location: {job_details['location']}

Job Description:
{job_details['job_description']}

Candidate Background:
{job_details['resume_summary']}

Please generate the following sections in valid JSON format:

1. likely_questions: Array of 8-10 interview questions (strings)
2. suggested_responses: Array of objects with "question" and "response" keys (top 5 questions with STAR method answers)
3. talking_points: Object with three arrays:
   - why_great_fit: 5-6 reasons why candidate is a good fit
   - achievements: 5-6 key achievements from candidate's background
   - questions_to_ask: 5-6 questions to ask the interviewer
4. company_research: Object with:
   - about_company: Brief description
   - recent_news: Array of 2-3 recent developments
   - culture_insights: Array of 2-3 culture points
   - key_values: Array of 3-4 company values
5. technical_prep: Object with:
   - key_concepts: Array of 5-6 concepts to review
   - potential_challenges: Array of 4-5 technical challenges
   - technologies_to_review: Array of 5-6 technologies

IMPORTANT: 
- Return ONLY valid JSON, no markdown formatting, no code blocks
- Make responses concise (2-3 sentences each)
- Base everything on the job description and candidate background provided
- Use the STAR method for suggested responses

Return the JSON now:"""

        response_text = self.call_ollama(prompt, system_prompt, max_tokens=4000)
        
        try:
            cleaned = response_text.strip()
            if cleaned.startswith('```'):
                lines = cleaned.split('\n')
                cleaned = '\n'.join(lines[1:-1]) if len(lines) > 2 else cleaned
                cleaned = cleaned.replace('```json', '').replace('```', '').strip()
            
            start = cleaned.find('{')
            end = cleaned.rfind('}') + 1
            if start >= 0 and end > start:
                json_str = cleaned[start:end]
                prep_content = json.loads(json_str)
                print("Successfully parsed AI response")
                return prep_content
            else:
                raise ValueError("No JSON object found in response")
                
        except json.JSONDecodeError as e:
            print(f"Failed to parse JSON from Ollama response: {e}")
            print("Raw response (first 500 chars):")
            print(response_text[:500])
            print("\nUsing fallback mock data instead...")
            return self._get_mock_prep_content()
        except Exception as e:
            print(f"Error processing Ollama response: {e}")
            print("Using fallback mock data instead...")
            return self._get_mock_prep_content()
    
    def _get_mock_prep_content(self):
        return {
            "likely_questions": [
                "Tell me about your experience with AI/ML workflow automation",
                "How have you integrated LLM APIs into production systems?",
                "Describe a challenging prompt engineering problem you solved",
                "What's your approach to monitoring AI system performance?",
                "How do you handle rate limits and costs with LLM APIs?",
                "Tell me about a time you automated a complex business workflow",
                "What's your experience with vector databases and RAG patterns?",
                "How do you ensure reliability in AI-powered applications?",
                "Describe your experience working in fintech or regulated industries",
                "Where do you see AI automation heading in the next 2-3 years?"
            ],
            "suggested_responses": [
                {
                    "question": "Tell me about your experience with AI/ML workflow automation",
                    "response": "At TechCorp, I built an automated recommendation pipeline that processed 100K+ user interactions daily. I designed the system to chain multiple ML models together, with fallback logic and monitoring. This reduced manual intervention by 80% and improved recommendation quality by 35%."
                },
                {
                    "question": "How have you integrated LLM APIs into production systems?",
                    "response": "I've integrated OpenAI and Anthropic APIs into several projects, implementing retry logic, cost tracking, and prompt caching. For one project, I built a content generation system that reduced API costs by 60% through intelligent prompt optimization and response caching strategies."
                },
                {
                    "question": "Describe a challenging prompt engineering problem you solved",
                    "response": "I needed to extract structured data from unstructured documents with high accuracy. After testing various approaches, I implemented a chain-of-thought prompting strategy with validation steps. This improved extraction accuracy from 75% to 94% and reduced hallucinations significantly."
                },
                {
                    "question": "What's your approach to monitoring AI system performance?",
                    "response": "I implement multi-layer monitoring: latency metrics, cost tracking, output quality scoring, and error rates. I use tools like Prometheus for metrics and build custom dashboards. For LLM systems, I track token usage patterns and implement alerting for quality degradation."
                },
                {
                    "question": "How do you handle rate limits and costs with LLM APIs?",
                    "response": "I implement exponential backoff for rate limits, use queue systems for batch processing, and cache responses when possible. I also set budget alerts and implement tiered processing where simpler tasks use cheaper models. This approach reduced costs by 50% in my last project while maintaining throughput."
                }
            ],
            "talking_points": {
                "why_great_fit": [
                    "4 years of production ML experience directly applicable to AI automation",
                    "Strong Python and API development skills - core requirements for the role",
                    "Proven track record building and scaling automated systems",
                    "Experience with modern LLM APIs and prompt engineering",
                    "Background in building reliable, production-grade systems",
                    "Passion for AI-powered automation and workflow optimization"
                ],
                "achievements": [
                    "Built recommendation engine processing 100K+ daily interactions",
                    "Reduced manual workflow time by 80% through intelligent automation",
                    "Improved ML model accuracy by 35% through systematic optimization",
                    "Cut LLM API costs by 60% through strategic prompt engineering",
                    "Contributed to open-source ML tooling with 500+ GitHub stars"
                ],
                "questions_to_ask": [
                    "What's the current tech stack for your AI automation workflows?",
                    "How does the team balance build vs. buy for AI tooling?",
                    "What are the biggest challenges in your current AI infrastructure?",
                    "How do you measure success for AI automation projects?",
                    "What's the team structure and collaboration model?",
                    "What opportunities are there for learning and growth in AI/ML?"
                ]
            },
            "company_research": {
                "about_company": "Wealthsimple is a Canadian fintech company offering online investment, trading, and financial tools. Known for user-friendly design and democratizing finance.",
                "recent_news": [
                    "Expanding AI capabilities across product suite",
                    "Growing engineering team focused on automation",
                    "Strong focus on customer experience and simplification"
                ],
                "culture_insights": [
                    "Values simplicity and user-centric design",
                    "Engineering-driven culture with focus on innovation",
                    "Collaborative environment with cross-functional teams"
                ],
                "key_values": [
                    "Put clients first",
                    "Simplify complexity",
                    "Think big, start small",
                    "Be radically candid"
                ]
            },
            "technical_prep": {
                "key_concepts": [
                    "Prompt engineering best practices (chain-of-thought, few-shot learning)",
                    "RAG (Retrieval Augmented Generation) architecture patterns",
                    "LLM API fundamentals (tokens, context windows, streaming)",
                    "Workflow automation patterns and error handling",
                    "Vector databases (Pinecone, Weaviate, Chroma)",
                    "API design and integration patterns"
                ],
                "potential_challenges": [
                    "Design a workflow automation system architecture",
                    "Optimize a slow/expensive LLM pipeline",
                    "Handle edge cases in AI-generated outputs",
                    "Implement retry logic for external API calls",
                    "Debug a prompt that's not producing desired results"
                ],
                "technologies_to_review": [
                    "Python async/await patterns for API calls",
                    "LangChain or similar orchestration frameworks",
                    "n8n or Make.com workflow concepts",
                    "Docker containerization basics",
                    "Cloud functions/serverless architecture",
                    "Monitoring and observability tools"
                ]
            }
        }
    
    def create_pdf_report(self, job_details, prep_content, output_path):
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#666666'),
            spaceAfter=20,
            alignment=TA_CENTER
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2563eb'),
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold'
        )
        
        subheading_style = ParagraphStyle(
            'CustomSubheading',
            parent=styles['Heading3'],
            fontSize=13,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=8,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        )
        
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['Normal'],
            fontSize=10,
            leading=14,
            spaceAfter=10,
            alignment=TA_JUSTIFY
        )
        
        bullet_style = ParagraphStyle(
            'CustomBullet',
            parent=styles['Normal'],
            fontSize=10,
            leading=14,
            spaceAfter=6,
            leftIndent=20,
            bulletIndent=10
        )
        
        story = []
        
        story.append(Paragraph("Interview Preparation Guide", title_style))
        story.append(Paragraph(
            f"{job_details['role']} at {job_details['company']}", 
            subtitle_style
        ))
        story.append(Paragraph(
            f"Generated on {datetime.now().strftime('%B %d, %Y')}", 
            subtitle_style
        ))
        story.append(Paragraph(
            "Powered by Ollama (Free Local AI)", 
            subtitle_style
        ))
        story.append(Spacer(1, 0.3*inch))
        
        job_data = [
            ['Role:', job_details['role']],
            ['Company:', job_details['company']],
            ['Location:', job_details['location']],
            ['Date Applied:', job_details['date_applied']],
        ]
        
        job_table = Table(job_data, colWidths=[1.5*inch, 4.5*inch])
        job_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f3f4f6')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        story.append(job_table)
        story.append(Spacer(1, 0.3*inch))
        
        story.append(Paragraph("1. Likely Interview Questions", heading_style))
        story.append(Paragraph(
            "Based on the job description and your background, here are the most probable questions:",
            body_style
        ))
        
        for i, question in enumerate(prep_content['likely_questions'], 1):
            story.append(Paragraph(f"<b>{i}.</b> {question}", bullet_style))
        
        story.append(PageBreak())
        
        story.append(Paragraph("2. Suggested Responses (STAR Method)", heading_style))
        story.append(Paragraph(
            "Here are detailed responses for the most critical questions. Practice these and adapt based on your experience.",
            body_style
        ))
        story.append(Spacer(1, 0.15*inch))
        
        for i, item in enumerate(prep_content['suggested_responses'], 1):
            story.append(Paragraph(f"<b>Q{i}: {item['question']}</b>", subheading_style))
            story.append(Paragraph(item['response'], body_style))
            story.append(Spacer(1, 0.1*inch))
        
        story.append(PageBreak())
        
        story.append(Paragraph("3. Key Talking Points", heading_style))
        
        story.append(Paragraph("<b>Why You're a Great Fit:</b>", subheading_style))
        for point in prep_content['talking_points']['why_great_fit']:
            story.append(Paragraph(f"• {point}", bullet_style))
        
        story.append(Spacer(1, 0.15*inch))
        story.append(Paragraph("<b>Your Key Achievements:</b>", subheading_style))
        for achievement in prep_content['talking_points']['achievements']:
            story.append(Paragraph(f"• {achievement}", bullet_style))
        
        story.append(Spacer(1, 0.15*inch))
        story.append(Paragraph("<b>Questions to Ask the Interviewer:</b>", subheading_style))
        for question in prep_content['talking_points']['questions_to_ask']:
            story.append(Paragraph(f"• {question}", bullet_style))
        
        story.append(PageBreak())
        
        story.append(Paragraph("4. Company Research Notes", heading_style))
        
        story.append(Paragraph("<b>About the Company:</b>", subheading_style))
        story.append(Paragraph(prep_content['company_research']['about_company'], body_style))
        
        story.append(Paragraph("<b>Recent News & Developments:</b>", subheading_style))
        news_items = prep_content['company_research']['recent_news']
        if isinstance(news_items, str): news_items = [news_items]
        for news in news_items:
            story.append(Paragraph(f"• {news}", bullet_style))
        
        story.append(Paragraph("<b>Culture Insights:</b>", subheading_style))
        insights = prep_content['company_research']['culture_insights']
        if isinstance(insights, str): insights = [insights]
        for insight in insights:
            story.append(Paragraph(f"• {insight}", bullet_style))
        
        story.append(Paragraph("<b>Key Company Values:</b>", subheading_style))
        values = prep_content['company_research']['key_values']
        if isinstance(values, str): values = [values]
        for value in values:
            story.append(Paragraph(f"• {value}", bullet_style))
        
        story.append(Paragraph("5. Technical Preparation", heading_style))
        
        story.append(Paragraph("<b>Key Concepts to Review:</b>", subheading_style))
        for concept in prep_content['technical_prep']['key_concepts']:
            story.append(Paragraph(f"• {concept}", bullet_style))
        
        story.append(Spacer(1, 0.15*inch))
        story.append(Paragraph("<b>Potential Technical Challenges:</b>", subheading_style))
        for challenge in prep_content['technical_prep']['potential_challenges']:
            story.append(Paragraph(f"• {challenge}", bullet_style))
        
        story.append(Spacer(1, 0.15*inch))
        story.append(Paragraph("<b>Technologies to Brush Up On:</b>", subheading_style))
        for tech in prep_content['technical_prep']['technologies_to_review']:
            story.append(Paragraph(f"• {tech}", bullet_style))
        
        story.append(Spacer(1, 0.5*inch))
        footer_style = ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.grey,
            alignment=TA_CENTER
        )
        story.append(Paragraph(
            f"Generated by Interview Prep AI (Ollama) • {datetime.now().strftime('%B %d, %Y')} • 100% Free & Local • Good luck!",
            footer_style
        ))
        
        doc.build(story)
        print(f"PDF created successfully: {output_path}")
    
    def process_job(self, job_id, output_dir=None):
        if output_dir is None:
            output_dir = os.getcwd()
        
        print(f"\n{'='*60}")
        print(f"Processing Job ID: {job_id}")
        print(f"{'='*60}\n")
        
        print("Step 1: Fetching job details from Notion...")
        job_details = self.fetch_job_details(job_id)
        
        if not job_details:
            print(f"Job {job_id} not found!")
            return None
        
        print(f"Found: {job_details['role']} at {job_details['company']}")
        print(f"Status: {job_details['status']}\n")
        
        print("Step 2: Generating AI-powered interview prep with Ollama...")
        print("This may take 30-60 seconds on first run...")
        prep_content = self.generate_interview_prep(job_details)
        print(f"Generated {len(prep_content['likely_questions'])} questions")
        print(f"Generated {len(prep_content['suggested_responses'])} detailed responses\n")
        
        print("Step 3: Creating professional PDF document...")
        output_filename = f"Interview_Prep_{job_details['company'].replace(' ', '_')}_{job_id}_Ollama.pdf"
        output_path = os.path.join(output_dir, output_filename)
        self.create_pdf_report(job_details, prep_content, output_path)
        
        print(f"\n{'='*60}")
        print(f"Interview prep complete!")
        print(f"Cost: $0.00 (100% free with Ollama!)")
        print(f"{'='*60}\n")
        
        return output_path


def main():
    
    try:
        generator = OllamaInterviewPrepGenerator(
            ollama_url="http://localhost:11434",
            model="llama3"
        )
    except Exception as e:
        print(f"\nFailed to initialize Ollama: {e}")
        print("\nQuick fix:")
        print("   1. Install Ollama: curl -fsSL https://ollama.com/install.sh | sh")
        print("   2. Start it: ollama run llama3")
        print("   3. Then run this script again")
        return None
    
    output_path = generator.process_job("job_001")
    
    if output_path:
        print(f"Output saved to: {output_path}")
        print("\nNext steps:")
        print("   1. Review the generated PDF")
        print("   2. Practice your responses out loud")
        print("   3. Research the company further")
        print("   4. Prepare 2-3 questions for the interviewer")
        print("\nYou're ready to ace this interview!")
        print("\nTotal cost: $0.00 - Completely free with Ollama!")
    
    return output_path


if __name__ == "__main__":
    main()