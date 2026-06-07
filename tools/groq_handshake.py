"""
Phase 2: Link - GROQ API Handshake Verification
Tests GROQ connectivity before full tool development
"""

import requests
import json
import os
from datetime import datetime

def verify_groq_connection(api_key):
    """
    Verify GROQ API is responding and credentials are valid
    Returns: {success: bool, message: str, model: str}
    """
    
    try:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # Test with a simple prompt
        payload = {
            "model": "openai/gpt-oss-120b",
            "messages": [
                {
                    "role": "system",
                    "content": "You are a QA expert. Respond with 'Ready for testing'."
                },
                {
                    "role": "user",
                    "content": "Say you are ready for testing."
                }
            ],
            "max_tokens": 100,
            "temperature": 0.7
        }
        
        url = "https://api.groq.com/openai/v1/chat/completions"
        
        print(f"[GROQ HANDSHAKE] Testing connection to: {url}")
        response = requests.post(url, json=payload, headers=headers, timeout=15)
        
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "endpoint": url,
            "model": "openai/gpt-oss-120b",
            "status_code": response.status_code,
            "success": response.status_code == 200
        }
        
        if response.status_code == 200:
            data = response.json()
            message_content = data['choices'][0]['message']['content']
            
            return {
                "success": True,
                "message": f"✅ GROQ connection verified! Model: openai/gpt-oss-120b (FREE)",
                "model": "openai/gpt-oss-120b",
                "response": message_content,
                "usage": data.get('usage', {}),
                "log": log_entry
            }
        else:
            return {
                "success": False,
                "message": f"❌ GROQ connection failed (HTTP {response.status_code}): {response.text}",
                "status_code": response.status_code,
                "log": log_entry
            }
            
    except Exception as e:
        return {
            "success": False,
            "message": f"❌ GROQ connection error: {str(e)}",
            "error": str(e),
            "log": {
                "timestamp": datetime.now().isoformat(),
                "error": str(e)
            }
        }


def generate_test_strategy_prompt(jira_data):
    """
    Create a system prompt for GROQ to generate test strategy
    """
    
    prompt = f"""You are an expert QA and Test Strategy Architect. Based on the JIRA issue data below, generate a comprehensive test strategy document with:
1. Overview (2-3 lines)
2. Test Scope (bullet points)
3. Test Approach (detailed steps)
4. Risk Matrix (5-7 identified risks with probability/impact)
5. Key Test Cases (list 5-10 critical test cases)

Format the response as a structured markdown document.

JIRA Data:
- Issue: {jira_data.get('key', 'N/A')}
- Summary: {jira_data.get('summary', 'N/A')}
- Description: {jira_data.get('description', 'N/A')}
- Status: {jira_data.get('status', 'N/A')}
- Assignee: {jira_data.get('assignee', 'N/A')}

Generate professional test strategy now:"""
    
    return prompt


def generate_test_strategy(api_key, jira_data):
    """
    Call GROQ API to generate test strategy based on JIRA data
    Returns: {success: bool, strategy: str, message: str}
    """
    
    try:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        system_prompt = "You are a QA expert specializing in test strategy creation. Generate comprehensive, professional test strategies with risk matrices."
        user_prompt = generate_test_strategy_prompt(jira_data)
        
        payload = {
            "model": "openai/gpt-oss-120b",
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            "max_tokens": 2000,
            "temperature": 0.7
        }
        
        url = "https://api.groq.com/openai/v1/chat/completions"
        
        print(f"[GROQ GENERATE] Generating test strategy for {jira_data.get('key', 'unknown')}...")
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            strategy_text = data['choices'][0]['message']['content']
            
            return {
                "success": True,
                "message": f"✅ Test strategy generated successfully",
                "strategy": strategy_text,
                "tokens_used": data.get('usage', {}).get('total_tokens', 'unknown')
            }
        else:
            return {
                "success": False,
                "message": f"❌ Generation failed (HTTP {response.status_code}): {response.text}",
                "status_code": response.status_code
            }
            
    except Exception as e:
        return {
            "success": False,
            "message": f"❌ Generation error: {str(e)}",
            "error": str(e)
        }


if __name__ == "__main__":
    # Load from .env for testing
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv('GROQ_KEY')
    
    print("="*60)
    print("PHASE 2: GROQ HANDSHAKE VERIFICATION")
    print("="*60)
    
    # Test 1: Verify connection
    result = verify_groq_connection(api_key)
    print(json.dumps(result, indent=2))
    
    # Test 2: Generate sample strategy
    if result['success']:
        print("\n" + "="*60)
        print("Testing strategy generation...")
        print("="*60)
        
        sample_jira = {
            "key": "VWO-048",
            "summary": "User Authentication Testing",
            "description": "Test authentication workflows including login, logout, and SSO",
            "status": "In Progress",
            "assignee": "Test Engineer"
        }
        
        gen_result = generate_test_strategy(api_key, sample_jira)
        print(f"✅ Generated strategy ({gen_result.get('tokens_used')} tokens):")
        print(gen_result.get('strategy', 'N/A'))
