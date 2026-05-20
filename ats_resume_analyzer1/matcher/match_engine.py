from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import sys
import os
import re

# Ensure we can import from sibling directories
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from nlp_engine.nlp_process import clean_text, extract_keywords
from nlp_engine.profile_analyzer import get_profile_analysis
from nlp_engine.domain_reference import detect_domain, analyze_against_domain
from nlp_engine.grammar_checker import check_spelling_grammar

def extract_links(text):
    """
    Extracts email, github, and leetcode links/usernames from the text.
    """
    links = {
        "email": None,
        "github": None,
        "leetcode": None
    }
    
    # Simple regex for email
    email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+[\.,][a-zA-Z]{2,}', text)
    if email_match:
        links["email"] = email_match.group(0)
        
    # Regex for GitHub (github.com/username)
    github_match = re.search(r'(?:https?://)?(?:www\.)?github\.com/([a-zA-Z0-9-]+)/?', text.lower())
    if github_match:
        links["github"] = github_match.group(0) # Return full matched link
        
    # Regex for LeetCode (leetcode.com/username or leetcode.com/u/username)
    leetcode_match = re.search(r'(?:https?://)?(?:www\.)?leetcode\.com/(?:u/)?([a-zA-Z0-9-]+)/?', text.lower())
    if leetcode_match:
        links["leetcode"] = leetcode_match.group(0)
        
    return links

def match_score(resume_text, job_desc, selected_domain="General Software Engineering", match_mode="domain"):
    """
    Calculates the ATS match score based on either a Job Description or a Target Domain.
    Returns a dictionary with score, matched keywords, missing, and suggestions.
    """
    # 1. Clean the text (lemmatize, remove stopwords)
    clean_resume = clean_text(resume_text)
    clean_jd = clean_text(job_desc)

    # 2. Extract Keywords
    resume_keywords = extract_keywords(resume_text)
    jd_keywords = extract_keywords(job_desc)
    
    # 3. Extract Links and analyze profile
    links = extract_links(resume_text)
    profile_analysis = get_profile_analysis(links)
    
    github_analysis = profile_analysis.get("github")
    leetcode_analysis = profile_analysis.get("leetcode")
    github_projects = github_analysis.get("github_projects", []) if github_analysis else []
    
    # 4. Mode-Specific Scoring Logic
    matched_keywords = set()
    missing_keywords = set()
    domain_analysis = {"domain_score": 0}
    base_score = 0
    suggestions = []
    
    if match_mode == "description":
        # JD Mode: Keyword Match & TF-IDF
        jd_keywords = extract_keywords(job_desc)
        matched_keywords = resume_keywords.intersection(jd_keywords)
        missing_keywords = jd_keywords.difference(resume_keywords)
        
        keyword_score = 0
        if jd_keywords:
            keyword_score = (len(matched_keywords) / len(jd_keywords)) * 100
            
        documents = [clean_resume, clean_jd]
        try:
            tfidf = TfidfVectorizer().fit_transform(documents)
            similarity = cosine_similarity(tfidf)
            tfidf_score = similarity[0][1] * 100
        except ValueError:
            tfidf_score = 0
            
        base_score = (tfidf_score * 0.6) + (keyword_score * 0.4)
        
        # JD specific suggestions
        important_missing = list(missing_keywords)[:5]
        if important_missing:
            suggestions.append(f"Consider adding these skills if you have them: {', '.join(important_missing).title()}")

    else:
        # Domain Mode: Analyze against predefined domain standards
        if selected_domain != "General Software Engineering":
            domain_analysis = analyze_against_domain(resume_keywords, selected_domain)
            base_score = domain_analysis["domain_score"]
            
            # Use domain missing core skills as 'missing_keywords' for UI logic
            missing_keywords = set(domain_analysis.get("missing_core", []))
            
            if domain_analysis.get("missing_core"):
                missing = domain_analysis["missing_core"][:3]
                suggestions.append(f"🎯 Domain Insight ({selected_domain}): To stand out for this role, industry standards expect skills like {', '.join(missing).title()}. Consider learning or adding these if applicable.")
        else:
            # Fallback for General - average scoring or require selecting a specific domain
            base_score = 75 # arbitrary baseline if they just chose "General" without a JD
            suggestions.append("You selected 'General Software Engineering'. For a more accurate score, try selecting a specific Target Domain or pasting a Job Description.")
            
    # 5. Add standard link bonuses (cap at 100)
    link_bonus = 0
    if links["email"]: link_bonus += 2
    if links["github"]: link_bonus += 4
    if links["leetcode"]: link_bonus += 4
    
    # 6. Check Spelling and Grammar
    # Note: We check the original raw text instead of clean text so we catch real errors
    grammar_analysis = check_spelling_grammar(resume_text)
    grammar_penalties = 0
    
    if grammar_analysis["error_count"] > 0:
        # Deduct 1.5 points per error, up to a maximum of 15 points
        grammar_penalties = min(15.0, grammar_analysis["error_count"] * 1.5)
        
    final_score = base_score + link_bonus - grammar_penalties
    
    # Ensure final score is between 0 and 100
    final_score = max(0.0, min(100.0, final_score))
    
    # 8. Generate Universal Suggestions
    if final_score < 50:
        suggestions.append("Your resume is missing many key requirements. Consider adding more measurable achievements and keywords.")
    
    if not links["email"]:
        suggestions.append("No email address found. Make sure your contact info is easy to read.")
    if not links["github"]:
        suggestions.append("Consider adding a link to your GitHub profile to showcase your code.")
        
    # Project-based Analysis (Check if any project mentions a missing keyword)
    if github_projects and missing_keywords:
        projects_with_missing_kws = set() # (keyword, project_name)
        for kw in missing_keywords:
            # only check keywords longer than 3 chars to avoid noise
            if len(kw) <= 3: continue 
            for proj in github_projects:
                proj_text = f"{proj.get('name', '')} {proj.get('description', '')}".lower()
                if kw in proj_text:
                    projects_with_missing_kws.add((kw, proj.get('name', '')))
                    
        if projects_with_missing_kws:
            added_proj_recs = 0
            for kw, p_name in list(projects_with_missing_kws):
                if added_proj_recs >= 2: break
                suggestions.append(f"💡 Recommendation: You mention '{kw.title()}' in your GitHub project '{p_name}', but it's missing from your resume. Adding it could boost your score!")
                added_proj_recs += 1

    # 9. Append Grammar Suggestions
    if grammar_analysis.get("suggestions"):
        suggestions.extend(grammar_analysis["suggestions"])

    return {
        "score": round(final_score, 2),
        "matched_keywords": list(matched_keywords),
        "missing_keywords": list(missing_keywords),
        "suggestions": suggestions,
        "links": links,
        "github_analysis": github_analysis,
        "leetcode_analysis": leetcode_analysis,
        "github_projects": github_projects,
        "match_mode": match_mode,
        "detected_job_domain": selected_domain if match_mode == "domain" else "General Software Engineering",
        "domain_score": round(domain_analysis["domain_score"], 2),
        "grammar_errors": grammar_analysis["error_count"],
        "grammar_analysis": grammar_analysis["errors"]
    }