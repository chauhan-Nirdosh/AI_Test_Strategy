"""
Phase 3: Architect - Test Strategy Generator (Layer 3: Tools)
Main logic for fetching JIRA data and generating test strategy via GROQ
"""

import requests
import base64
import json
import os
from datetime import datetime
import uuid

class TestStrategyGenerator:
    def __init__(self, jira_email, jira_token, jira_url, groq_key):
        self.jira_email = jira_email
        self.jira_token = jira_token
        self.jira_url = jira_url.rstrip('/')
        self.groq_key = groq_key
        self.tmp_dir = os.path.join(os.path.dirname(__file__), '..', '.tmp')
        os.makedirs(self.tmp_dir, exist_ok=True)
        
    def _log(self, message, level="INFO"):
        """Log with timestamp"""
        timestamp = datetime.now().isoformat()
        print(f"[{timestamp}] [{level}] {message}")
    
    def _save_tmp(self, filename, data):
        """Save data to .tmp directory"""
        filepath = os.path.join(self.tmp_dir, filename)
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        self._log(f"Saved to .tmp/{filename}")
        return filepath
    
    def fetch_jira_issue(self, issue_key):
        """
        Fetch JIRA issue and extract key data
        Returns: {success: bool, data: dict, error: str}
        """
        try:
            # Create auth header
            auth_string = base64.b64encode(f"{self.jira_email}:{self.jira_token}".encode()).decode()
            headers = {
                "Authorization": f"Basic {auth_string}",
                "Accept": "application/json"
            }
            
            url = f"{self.jira_url}/rest/api/3/issues/{issue_key}"
            self._log(f"Fetching JIRA issue: {issue_key}")
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code != 200:
                return {
                    "success": False,
                    "error": f"JIRA API returned HTTP {response.status_code}: {response.text}"
                }
            
            raw_data = response.json()
            self._save_tmp(f"jira_response_{issue_key}.json", raw_data)
            
            # Extract relevant fields
            fields = raw_data.get('fields', {})
            extracted = {
                "key": raw_data.get('key'),
                "summary": fields.get('summary', 'N/A'),
                "description": fields.get('description', 'N/A'),
                "status": fields.get('status', {}).get('name', 'N/A'),
                "assignee": fields.get('assignee', {}).get('displayName', 'Unassigned'),
                "priority": fields.get('priority', {}).get('name', 'Medium'),
                "labels": fields.get('labels', []),
                "created": fields.get('created', 'N/A'),
                "updated": fields.get('updated', 'N/A')
            }
            
            self._log(f"✅ Issue fetched: {extracted['key']} - {extracted['summary']}")
            
            return {
                "success": True,
                "data": extracted
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to fetch JIRA issue: {str(e)}"
            }
    
    def generate_strategy_via_groq(self, jira_data):
        """
        Call GROQ API to generate test strategy
        Returns: {success: bool, strategy: str, usage: dict, error: str}
        """
        try:
            headers = {
                "Authorization": f"Bearer {self.groq_key}",
                "Content-Type": "application/json"
            }
            
            # Build prompt
            system_prompt = """You are an expert QA and Test Strategy Architect. Generate comprehensive, professional test strategies with:
1. Clear overview
2. Detailed test scope
3. Test approach and methodology
4. Risk matrix with specific risks
5. Key test cases and scenarios

Format response as clean markdown with proper sections."""
            
            user_prompt = f"""Generate a test strategy for this JIRA issue:

**Issue Key:** {jira_data.get('key')}
**Summary:** {jira_data.get('summary')}
**Description:** {jira_data.get('description')}
**Status:** {jira_data.get('status')}
**Priority:** {jira_data.get('priority')}
**Assignee:** {jira_data.get('assignee')}

Create a professional test strategy document with:
- 2-3 line overview
- 5-7 test scope points
- 3-4 test approach steps
- Risk matrix (at least 5 risks with probability/impact)
- 8-10 key test cases

Format as clean markdown."""
            
            payload = {
                "model": "openai/gpt-oss-120b",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                "max_tokens": 2500,
                "temperature": 0.7
            }
            
            url = "https://api.groq.com/openai/v1/chat/completions"
            self._log(f"Calling GROQ API to generate strategy...")
            
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            
            if response.status_code != 200:
                return {
                    "success": False,
                    "error": f"GROQ API returned HTTP {response.status_code}: {response.text}"
                }
            
            data = response.json()
            strategy_text = data['choices'][0]['message']['content']
            usage = data.get('usage', {})
            
            self._save_tmp(f"groq_response_{jira_data.get('key')}.json", {
                "issue": jira_data.get('key'),
                "strategy": strategy_text,
                "usage": usage
            })
            
            self._log(f"✅ Strategy generated ({usage.get('total_tokens', 'unknown')} tokens)")
            
            return {
                "success": True,
                "strategy": strategy_text,
                "usage": usage
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to generate strategy: {str(e)}"
            }
    
    def create_final_document(self, jira_data, strategy_text):
        """
        Create final structured document combining JIRA data + generated strategy
        Returns: {success: bool, document: dict, error: str}
        """
        try:
            doc = {
                "document_id": str(uuid.uuid4()),
                "jira_id": jira_data.get('key'),
                "title": f"Test Strategy - {jira_data.get('key')}",
                "created_at": datetime.now().isoformat(),
                "jira_data": jira_data,
                "generated_strategy": strategy_text,
                "metadata": {
                    "generator": "GROQ API (openai/gpt-oss-120b)",
                    "framework": "BLAST Phase 3 - Architect",
                    "version": "1.0"
                }
            }
            
            self._save_tmp(f"test_strategy_{jira_data.get('key')}.json", doc)
            self._log(f"✅ Final document created: {doc['document_id']}")
            
            return {
                "success": True,
                "document": doc
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to create document: {str(e)}"
            }
    
    def generate_full_strategy(self, issue_key):
        """
        Main orchestration: fetch JIRA → generate strategy → create document
        Returns: {success: bool, document: dict, error: str}
        """
        self._log(f"Starting test strategy generation for {issue_key}")
        
        # Step 1: Fetch JIRA
        jira_result = self.fetch_jira_issue(issue_key)
        if not jira_result['success']:
            return {"success": False, "error": jira_result['error']}
        
        jira_data = jira_result['data']
        
        # Step 2: Generate strategy
        gen_result = self.generate_strategy_via_groq(jira_data)
        if not gen_result['success']:
            return {"success": False, "error": gen_result['error']}
        
        strategy_text = gen_result['strategy']
        
        # Step 3: Create document
        doc_result = self.create_final_document(jira_data, strategy_text)
        if not doc_result['success']:
            return {"success": False, "error": doc_result['error']}
        
        self._log(f"✅ COMPLETE: Test strategy generated successfully!")
        
        return {
            "success": True,
            "document": doc_result['document']
        }


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    generator = TestStrategyGenerator(
        jira_email=os.getenv('JIRA_EMAIL'),
        jira_token=os.getenv('JIRA_TOKEN'),
        jira_url=os.getenv('JIRA_URL'),
        groq_key=os.getenv('GROQ_KEY')
    )
    
    result = generator.generate_full_strategy('VWO-048')
    print("\n" + "="*60)
    print("FINAL RESULT:")
    print("="*60)
    print(json.dumps(result, indent=2, default=str))
