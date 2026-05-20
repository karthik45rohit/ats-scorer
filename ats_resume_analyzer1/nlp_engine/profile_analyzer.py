import requests
from bs4 import BeautifulSoup
import re
from collections import Counter

def analyze_github(github_url):
    """
    Scrapes a GitHub profile to find pinned repositories and top languages.
    Returns a dictionary with extracted languages and projects.
    """
    if not github_url:
        return {"languages": [], "projects": []}
        
    if not github_url.startswith("http"):
        github_url = "https://" + github_url
        
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(github_url, headers=headers, timeout=5)
        
        if response.status_code != 200:
            return {"languages": [], "projects": []}
            
        soup = BeautifulSoup(response.text, 'html.parser')
        language_spans = soup.find_all('span', itemprop='programmingLanguage')
        
        languages = [span.text.strip() for span in language_spans]
        
        # Scrape pinned repositories
        projects = []
        pinned_items = soup.find_all('div', class_='pinned-item-list-item-content')
        for item in pinned_items:
            name_elem = item.find('span', class_='repo')
            desc_elem = item.find('p', class_='pinned-item-desc')
            
            # Find the star count
            stars = 0
            # Look for the link that contains the starrers
            star_link = item.find('a', href=re.compile(r'/stargazers$'))
            if star_link:
                star_text = star_link.text.strip().replace(',', '')
                # Handle 'k' formatting like '1.5k'
                if 'k' in star_text.lower():
                    stars = int(float(star_text.lower().replace('k', '')) * 1000)
                elif star_text.isdigit():
                    stars = int(star_text)

            if name_elem:
                project_name = name_elem.text.strip()
                project_desc = desc_elem.text.strip() if desc_elem else ""
                projects.append({
                    "name": project_name, 
                    "description": project_desc,
                    "stars": stars
                })
                
        # Sort projects by stars in descending order
        projects.sort(key=lambda x: x["stars"], reverse=True)
                
        return {"languages": languages, "projects": projects}
        
    except Exception as e:
        print(f"Error analyzing GitHub: {e}")
        return {"languages": [], "projects": []}

def analyze_leetcode(leetcode_url):
    """
    Attempts to extract tags and languages from LeetCode via GraphQL.
    Returns a tuple: (list of tags, list of languages).
    """
    if not leetcode_url:
        return ([], [])
        
    match = re.search(r'leetcode\.com/(?:u/)?([a-zA-Z0-9_-]+)', leetcode_url)
    if not match:
        return ([], [])
        
    username = match.group(1)
    
    try:
        url = "https://leetcode.com/graphql"
        headers = {'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}
        
        # Query for both tags and languages
        payload = {
            "query": """
            query userProfile($username: String!) {
              matchedUser(username: $username) {
                tagProblemCounts {
                  advanced { tagName problemsSolved }
                  intermediate { tagName problemsSolved }
                  fundamental { tagName problemsSolved }
                }
                languageProblemCount {
                  languageName
                  problemsSolved
                }
              }
            }
            """,
            "variables": {"username": username}
        }
        
        response = requests.post(url, json=payload, headers=headers, timeout=5)
        
        tags = []
        languages = []
        
        if response.status_code == 200:
            data = response.json()
            user_data = data.get('data', {}).get('matchedUser')
            
            if user_data:
                # Extract tags
                counts = user_data.get('tagProblemCounts', {})
                for level in ['advanced', 'intermediate', 'fundamental']:
                    for tag_info in counts.get(level, []):
                        if tag_info['problemsSolved'] > 0:
                            tags.append(tag_info['tagName'])
                            
                # Extract languages
                lang_counts = user_data.get('languageProblemCount', [])
                for lang_info in lang_counts:
                    if lang_info['problemsSolved'] > 0:
                        # Append it multiple times based on solved count to weight it? 
                        # Or just append once as "known". Let's weight it easily:
                        # If they solved > 50, add it 3 times. > 10, 2 times.
                        solved = lang_info['problemsSolved']
                        lang_name = lang_info['languageName']
                        
                        languages.append(lang_name)
                        if solved > 10: languages.append(lang_name)
                        if solved > 50: languages.append(lang_name)
                        
        return (tags, languages)
        
    except Exception as e:
        print(f"Error analyzing LeetCode: {e}")
        return ([], [])

def determine_domain(keywords):
    """
    Simple heuristic to map languages/tags to a primary job domain.
    """
    if not keywords:
        return None
        
    domains = {
        "Frontend Engineering": ["javascript", "typescript", "html", "css", "react", "vue", "angular"],
        "Backend Engineering": ["python", "java", "go", "c++", "c#", "ruby", "php", "rust", "node.js"],
        "Data Science / ML": ["python", "jupyter notebook", "r", "julia", "machine learning", "math", "statistics", "pandas"],
        "Mobile Development": ["swift", "kotlin", "dart", "objective-c", "java"],
        "Algorithmic Problem Solving": ["dynamic programming", "graphs", "trees", "math", "greedy", "sorting"]
    }
    
    scores = {domain: 0 for domain in domains}
    keywords_lower = [k.lower() for k in keywords]
    
    for kw in keywords_lower:
        for domain, domain_kws in domains.items():
            if kw in domain_kws:
                scores[domain] += 1
                
    best_domain = max(scores, key=scores.get)
    if scores[best_domain] == 0:
        return None
    return best_domain


def get_profile_analysis(links):
    """
    Takes the extracted links dict and returns domains and top languages separately for GitHub and LeetCode.
    """
    github_analysis = None
    leetcode_analysis = None
    
    if links.get('github'):
        gh_data = analyze_github(links['github'])
        gh_langs = []
        github_projects = []
        if isinstance(gh_data, dict):
            gh_langs = gh_data.get("languages", [])
            github_projects = gh_data.get("projects", [])
        else:
            gh_langs = gh_data
            
        domain_rec = determine_domain(gh_langs)
        
        top_language = None
        if gh_langs:
            standardized_langs = []
            for lang in gh_langs:
                l = lang.lower()
                if l == "jupyter notebook": l = "python"
                if l == "ts": l = "typescript"
                if l == "js": l = "javascript"
                standardized_langs.append(l.title())
            counter = Counter(standardized_langs)
            top_language = counter.most_common(1)[0][0]
            
        github_analysis = {
            "domain": domain_rec,
            "top_language": top_language,
            "github_projects": github_projects
        }
            
    if links.get('leetcode'):
        lc_tags, lc_langs = analyze_leetcode(links['leetcode'])
        domain_rec = determine_domain(lc_tags + lc_langs)
        
        top_language = None
        if lc_langs:
            standardized_langs = []
            for lang in lc_langs:
                l = lang.lower()
                if l == "jupyter notebook": l = "python"
                if l == "ts": l = "typescript"
                if l == "js": l = "javascript"
                standardized_langs.append(l.title())
            counter = Counter(standardized_langs)
            top_language = counter.most_common(1)[0][0]
            
        top_tags = []
        if lc_tags:
            tag_counter = Counter(lc_tags)
            top_tags = [tag for tag, count in tag_counter.most_common(3)]
            
        leetcode_analysis = {
            "domain": domain_rec,
            "top_language": top_language,
            "top_tags": top_tags
        }
        
    return {
        "github": github_analysis,
        "leetcode": leetcode_analysis
    }

if __name__ == "__main__":
    links = {
        "github": "https://github.com/torvalds",
        "leetcode": "https://leetcode.com/u/lee215/"
    }
    print(get_profile_analysis(links))
