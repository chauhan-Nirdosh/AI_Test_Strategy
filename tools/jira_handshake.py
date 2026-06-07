"""
Phase 2: Link - JIRA API Handshake Verification
Tests JIRA connectivity before full tool development
"""

import requests
import base64
import json
import os
from datetime import datetime

def verify_jira_connection(email, token, url):
    """
    Verify JIRA API is responding and credentials are valid
    Returns: {success: bool, message: str, response: dict}
    """
    
    try:
        # Sanitize URL
        if not url.endswith('/'):
            url = url + '/'
        
        # Create Basic Auth header
        auth_string = base64.b64encode(f"{email}:{token}".encode()).decode()
        headers = {
            "Authorization": f"Basic {auth_string}",
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
        
        # Test endpoint - Get current user to verify auth
        test_url = f"{url}rest/api/3/myself"
        
        print(f"[JIRA HANDSHAKE] Testing connection to: {test_url}")
        response = requests.get(test_url, headers=headers, timeout=10)
        
        # Log response (without credentials)
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "endpoint": test_url,
            "status_code": response.status_code,
            "success": response.status_code == 200
        }
        
        if response.status_code == 200:
            data = response.json()
            return {
                "success": True,
                "message": f"✅ JIRA connection verified! User: {data.get('displayName', 'Unknown')}",
                "user": data.get('displayName'),
                "email": data.get('emailAddress'),
                "log": log_entry
            }
        else:
            return {
                "success": False,
                "message": f"❌ JIRA connection failed (HTTP {response.status_code}): {response.text}",
                "status_code": response.status_code,
                "log": log_entry
            }
            
    except Exception as e:
        return {
            "success": False,
            "message": f"❌ JIRA connection error: {str(e)}",
            "error": str(e),
            "log": {
                "timestamp": datetime.now().isoformat(),
                "error": str(e)
            }
        }


def fetch_jira_issue(email, token, url, issue_key):
    """
    Fetch a specific JIRA issue to test data retrieval
    Returns: {success: bool, data: dict, message: str}
    """
    
    try:
        # Sanitize URL
        if not url.endswith('/'):
            url = url + '/'
        
        # Create Basic Auth header
        auth_string = base64.b64encode(f"{email}:{token}".encode()).decode()
        headers = {
            "Authorization": f"Basic {auth_string}",
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
        
        # Fetch issue
        issue_url = f"{url}rest/api/3/issues/{issue_key}"
        
        print(f"[JIRA FETCH] Fetching issue: {issue_url}")
        response = requests.get(issue_url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            extracted = {
                "key": data.get('key'),
                "summary": data.get('fields', {}).get('summary'),
                "description": data.get('fields', {}).get('description'),
                "status": data.get('fields', {}).get('status', {}).get('name'),
                "assignee": data.get('fields', {}).get('assignee', {}).get('displayName'),
            }
            
            return {
                "success": True,
                "message": f"✅ Issue {issue_key} fetched successfully",
                "data": extracted,
                "raw": data
            }
        else:
            return {
                "success": False,
                "message": f"❌ Issue fetch failed (HTTP {response.status_code}): {response.text}",
                "status_code": response.status_code
            }
            
    except Exception as e:
        return {
            "success": False,
            "message": f"❌ Issue fetch error: {str(e)}",
            "error": str(e)
        }


if __name__ == "__main__":
    # Load from .env for testing
    from dotenv import load_dotenv
    load_dotenv()
    
    email = os.getenv('JIRA_EMAIL')
    token = os.getenv('JIRA_TOKEN')
    url = os.getenv('JIRA_URL')
    
    print("="*60)
    print("PHASE 2: JIRA HANDSHAKE VERIFICATION")
    print("="*60)
    
    # Test 1: Verify connection
    result = verify_jira_connection(email, token, url)
    print(json.dumps(result, indent=2))
    
    # Test 2: Fetch sample issue (VWO-048)
    if result['success']:
        print("\n" + "="*60)
        print("Testing issue fetch...")
        print("="*60)
        issue_result = fetch_jira_issue(email, token, url, 'VWO-048')
        print(json.dumps(issue_result, indent=2))
