"""
Backend API Server - Phase 3 Layer 2: Navigation
Connects React frontend to Python tools (test_strategy_generator.py)
Routes requests → Python logic → returns JSON responses
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import sys
import json
from dotenv import load_dotenv
from datetime import datetime

# Add tools directory to path
tools_dir = os.path.join(os.path.dirname(__file__), 'tools')
sys.path.insert(0, tools_dir)

from test_strategy_generator import TestStrategyGenerator

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Health check endpoint
@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "ok",
        "timestamp": datetime.now().isoformat(),
        "service": "Test Strategy Generator API"
    })

# Verification endpoints (Phase 2 - Link)
@app.route('/api/verify/jira', methods=['POST'])
def verify_jira():
    """
    Verify JIRA connection
    Request: {email, token, url}
    Response: {success, message, user, error}
    """
    try:
        data = request.json
        email = data.get('email')
        token = data.get('token')
        url = data.get('url')
        
        # Validate inputs
        if not all([email, token, url]):
            return jsonify({
                "success": False,
                "error": "Missing required fields: email, token, url"
            }), 400
        
        # Create generator instance
        generator = TestStrategyGenerator(email, token, url, os.getenv('GROQ_KEY', 'placeholder'))
        result = generator.fetch_jira_issue('VWO-048')  # Test with VWO-048
        
        if result['success']:
            return jsonify({
                "success": True,
                "message": "✅ JIRA connection verified",
                "data": result['data']
            })
        else:
            return jsonify({
                "success": False,
                "error": result['error']
            }), 400
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/verify/groq', methods=['POST'])
def verify_groq():
    """
    Verify GROQ connection
    Request: {api_key}
    Response: {success, message, model, error}
    """
    try:
        data = request.json
        api_key = data.get('api_key')
        
        if not api_key:
            return jsonify({
                "success": False,
                "error": "Missing api_key"
            }), 400
        
        # Import GROQ handshake
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'tools'))
        from groq_handshake import verify_groq_connection
        
        result = verify_groq_connection(api_key)
        
        if result['success']:
            return jsonify({
                "success": True,
                "message": "✅ GROQ connection verified",
                "model": result['model']
            })
        else:
            return jsonify({
                "success": False,
                "error": result['error']
            }), 400
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# Main generation endpoint (Phase 3+)
@app.route('/api/generate', methods=['POST'])
def generate_strategy():
    """
    Generate test strategy
    Request: {
        jira_email, jira_token, jira_url,
        groq_api_key,
        jira_issue_id (e.g., VWO-048)
    }
    Response: {success, document, error}
    """
    try:
        data = request.json
        
        # Extract and validate inputs
        jira_email = data.get('jira_email')
        jira_token = data.get('jira_token')
        jira_url = data.get('jira_url')
        groq_key = data.get('groq_api_key')
        issue_id = data.get('jira_issue_id', 'VWO-048')
        
        # Validate required fields
        missing_fields = []
        if not jira_email:
            missing_fields.append('jira_email')
        if not jira_token:
            missing_fields.append('jira_token')
        if not jira_url:
            missing_fields.append('jira_url')
        if not groq_key:
            missing_fields.append('groq_api_key')
        
        if missing_fields:
            return jsonify({
                "success": False,
                "error": f"Missing required fields: {', '.join(missing_fields)}"
            }), 400
        
        # Create generator and run pipeline
        generator = TestStrategyGenerator(jira_email, jira_token, jira_url, groq_key)
        result = generator.generate_full_strategy(issue_id)
        
        if result['success']:
            document = result['document']
            return jsonify({
                "success": True,
                "message": "✅ Test strategy generated successfully",
                "document": document
            })
        else:
            return jsonify({
                "success": False,
                "error": result['error']
            }), 400
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500


# Download strategy endpoint
@app.route('/api/download/<doc_id>', methods=['GET'])
def download_strategy(doc_id):
    """
    Download generated strategy as text
    Returns: Plain text markdown file
    """
    try:
        # Get file from .tmp
        tmp_dir = os.path.join(os.path.dirname(__file__), '.tmp')
        filepath = os.path.join(tmp_dir, f'test_strategy_{doc_id}.json')
        
        if not os.path.exists(filepath):
            return jsonify({"error": "Document not found"}), 404
        
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        # Return strategy text
        strategy_text = data.get('generated_strategy', '')
        
        return strategy_text, 200, {
            'Content-Type': 'text/plain',
            'Content-Disposition': f'attachment; filename=test_strategy_{doc_id}.txt'
        }
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Internal server error"}), 500


if __name__ == '__main__':
    print("="*60)
    print("Test Strategy Generator - Backend API")
    print("="*60)
    print("Starting Flask server...")
    print("Endpoints:")
    print("  GET  /health")
    print("  POST /api/verify/jira")
    print("  POST /api/verify/groq")
    print("  POST /api/generate")
    print("  GET  /api/download/<doc_id>")
    print("="*60)
    
    # Run on port 5000
    app.run(debug=True, host='0.0.0.0', port=5000)
