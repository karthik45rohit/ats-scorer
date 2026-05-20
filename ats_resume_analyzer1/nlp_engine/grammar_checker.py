import requests
import re
import logging

# Set up logging for fallback scenarios
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

LANGUAGETOOL_API_URL = "https://api.languagetoolplus.com/v2/check"

def check_spelling_grammar(text, language='en-US'):
    """
    Checks the given text for spelling and grammar errors using the public LanguageTool API.
    Returns:
        dict: A dictionary containing 'error_count', 'errors' (list of detailed errors),
              and 'suggestions' (high-level actionable feedback).
    """
    result = {
        "error_count": 0,
        "errors": [],
        "suggestions": []
    }
    
    if not text or not text.strip():
        return result
        
    # LanguageTool API has limits, so we limit the text length checking (e.g., first 5000 chars)
    # Most resumes won't exceed this, but it's safe for free API usage tier.
    text_to_check = text[:5000]
    
    data = {
        'text': text_to_check,
        'language': language
    }
    
    try:
        response = requests.post(LANGUAGETOOL_API_URL, data=data, timeout=10)
        
        if response.status_code == 200:
            api_result = response.json()
            matches = api_result.get('matches', [])
            
            # Filter out formatting/whitespace errors which are common in parsed PDFs
            filtered_matches = []
            for match in matches:
                # Ignore whitespace rules and simple typographics usually caused by PDF parsing
                rule_id = match.get('rule', {}).get('id', '')
                if rule_id in ['WHITESPACE_RULE', 'EN_QUOTES']:
                    continue
                filtered_matches.append(match)
                
            result["error_count"] = len(filtered_matches)
            
            for match in filtered_matches:
                error_msg = match.get('message', 'Grammar/Spelling error')
                short_msg = match.get('shortMessage', '')
                
                # Get the context of the error
                context = match.get('context', {})
                context_text = context.get('text', '')
                offset = context.get('offset', 0)
                length = context.get('length', 0)
                
                error_word = context_text[offset:offset+length]
                replacements = [r['value'] for r in match.get('replacements', [])[:3]] # top 3
                
                error_info = {
                    "message": error_msg,
                    "type": short_msg,
                    "word": error_word,
                    "replacements": replacements
                }
                result["errors"].append(error_info)
                
            # Generate high-level suggestions based on findings
            if result["error_count"] > 0:
                result["suggestions"].append(f"Found {result['error_count']} potential spelling/grammar issues.")
                
                # Extract some specific fixes as examples
                spelling_errors = [e for e in result["errors"] if 'Spelling' in e.get('type', '')]
                grammar_errors = [e for e in result["errors"] if 'Spelling' not in e.get('type', '')]
                
                if spelling_errors:
                    examples = [f"'{e['word']}' (Did you mean {', '.join(e['replacements']) if e['replacements'] else 'something else'}?)" for e in spelling_errors[:2]]
                    result["suggestions"].append(f"Check spelling for: {', '.join(examples)}")
                    
                if grammar_errors:
                    result["suggestions"].append(f"Check grammar: {grammar_errors[0]['message']} (e.g. at '{grammar_errors[0]['word']}')")
                    
        else:
            logger.warning(f"LanguageTool API returned status code {response.status_code}. Skipping grammar check.")
            
    except requests.exceptions.RequestException as e:
        logger.warning(f"Failed to connect to LanguageTool API: {e}. Skipping grammar check.")
        
    return result
