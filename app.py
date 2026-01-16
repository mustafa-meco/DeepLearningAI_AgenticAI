from flask import Flask, render_template, request, session, redirect, url_for, flash, Response, send_file, jsonify
import markdown
import secrets
import os
from openai import OpenAI
from agent_service import ResearchAgent

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
REPORTS_DIR = "reports"
os.makedirs(REPORTS_DIR, exist_ok=True)

def get_agent():
    nebius_api_key = session.get('nebius_api_key')
    tavily_api_key = session.get('tavily_api_key')
    nebius_base_url = session.get('nebius_base_url', "https://api.studio.nebius.ai/v1/")
    model_name = session.get('model_name', "meta-llama/Llama-3.3-70B-Instruct")

    if not nebius_api_key or not tavily_api_key:
        return None
    
    return ResearchAgent(
        llm_api_key=nebius_api_key,
        tavily_api_key=tavily_api_key,
        llm_base_url=nebius_base_url,
        model_name=model_name
    )

@app.route('/api/models', methods=['POST'])
def get_models():
    data = request.json
    api_key = data.get('api_key')
    base_url = data.get('base_url')
    
    if not api_key or not base_url:
        return jsonify({'error': 'Missing API Key or Base URL'}), 400

    try:
        client = OpenAI(base_url=base_url, api_key=api_key)
        models = client.models.list()
        model_ids = [m.id for m in models]
        return jsonify({'models': model_ids})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/', methods=['GET'])
def index():
    if not session.get('nebius_api_key') or not session.get('tavily_api_key'):
        return redirect(url_for('settings'))
    return render_template('index.html')

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if request.method == 'POST':
        session['nebius_api_key'] = request.form.get('nebius_api_key')
        session['nebius_base_url'] = request.form.get('nebius_base_url')
        session['model_name'] = request.form.get('model_name')
        session['tavily_api_key'] = request.form.get('tavily_api_key')
        flash('Settings saved!', 'success')
        return redirect(url_for('index'))
    return render_template('settings.html')

@app.route('/research', methods=['POST'])
def research():
    topic = request.form.get('topic')
    agent = get_agent()
    if not agent:
        return "Error: API Keys not set.", 403

    def generate():
        # HTML Header for streaming response to look like a page initially
        yield """
        <html>
        <head>
            <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
            <style>
                body { background: #0f172a; color: #94a3b8; font-family: 'Inter', sans-serif; padding: 2rem; display: flex; justify-content: center; }
                .container { max-width: 800px; width: 100%; }
                .log-line { margin-bottom: 0.5rem; border-left: 2px solid #38bdf8; padding-left: 1rem; animation: fadeIn 0.3s ease; }
                @keyframes fadeIn { from { opacity: 0; transform: translateX(-10px); } to { opacity: 1; transform: translateX(0); } }
                h2 { color: #f1f5f9; }
            </style>
        </head>
        <body>
        <div class="container">
        <h2>Researching: """ + topic + """</h2>
        <div id="logs">
        """
        
        final_report = ""
        report_started = False
        
        try:
            for log in agent.run_research(topic):
                if log == "--- FINAL REPORT START ---\n":
                    report_started = True
                    continue
                
                if report_started:
                    final_report = log
                else:
                    # Clean output for HTML view
                    clean_log = log.replace('\n', '<br>')
                    yield f'<div class="log-line">{clean_log}</div><script>window.scrollTo(0,document.body.scrollHeight);</script>\n'
            
            # Save report
            report_id = secrets.token_hex(8)
            report_path = os.path.join(REPORTS_DIR, f"{report_id}.md")
            with open(report_path, "w", encoding="utf-8") as f:
                f.write(final_report)
                
            # Redirect
            yield f'<script>window.location.href = "/result/{report_id}";</script>'
            yield "</div></body></html>"
            
        except Exception as e:
            yield f'<div class="log-line" style="border-color: red; color: red;">Error: {str(e)}</div>'

    return Response(generate(), mimetype='text/html')

@app.route('/result/<report_id>')
def result(report_id):
    report_path = os.path.join(REPORTS_DIR, f"{report_id}.md")
    if not os.path.exists(report_path):
        return "Report not found", 404
        
    with open(report_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    html_content = markdown.markdown(content)
    return render_template('result.html', content=html_content, report_id=report_id)

@app.route('/download/<report_id>')
def download(report_id):
    report_path = os.path.join(REPORTS_DIR, f"{report_id}.md")
    if not os.path.exists(report_path):
        return "Report not found", 404
    return send_file(report_path, as_attachment=True, download_name=f"research_report_{report_id}.md")

if __name__ == '__main__':
    app.run(debug=True, port=8000)
