from flask import Flask, request, jsonify, send_from_directory
from interview_prep_generator_ollama import OllamaInterviewPrepGenerator
import os
import json

app = Flask(__name__)
generator = OllamaInterviewPrepGenerator()

@app.route('/generate-pdf', methods=['POST'])
def generate_pdf():
    # n8n sends the data in the body
    data = request.json
    
    # Handle the case where n8n sends a list instead of a single object
    if isinstance(data, list) and len(data) > 0:
        data = data[0]

    # 1. Extract and Parse data
    job_details = data.get('job_details')
    prep_content = data.get('prep_content')
    filename = data.get('filename', f"Interview_Prep_{int(os.times().elapsed)}.pdf")

    # Helper function to ensure we have a dictionary
    def ensure_dict(val):
        if isinstance(val, str):
            try:
                return json.loads(val)
            except:
                return {}
        return val if isinstance(val, dict) else {}

    job_details = ensure_dict(job_details)
    prep_content = ensure_dict(prep_content)

    # 2. Define the output path
    output_filename = os.path.join("pdfs", filename)

    try:
        # 3. Create PDF
        # Note: Your generator class likely still uses the logic for ReportLab
        output_path = generator.create_pdf_report(
            job_details=job_details,
            prep_content=prep_content,
            output_path=output_filename
        )
        
        return jsonify({
            'pdf_url': f'http://127.0.0.1:5000/pdfs/{filename}',
            'success': True,
            'filename': filename
        })
    except Exception as e:
        print(f"Error generating PDF: {str(e)}") # Log the error for debugging
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/pdfs/<path:filename>')
def serve_pdf(filename):
    return send_from_directory('pdfs', filename)

if __name__ == '__main__':
    os.makedirs('./pdfs', exist_ok=True)
    app.run(host='0.0.0.0', port=5000, debug=True)