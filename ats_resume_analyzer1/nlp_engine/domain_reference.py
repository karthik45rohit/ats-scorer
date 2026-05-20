# Define modern job domains with core keywords, plus bonus and experience modifiers

JOB_DOMAINS = {
    "Python Full Stack": {
        "core_skills": [
            "python", "django", "flask", "fastapi", "javascript", "react", "vue",
            "html", "css", "sql", "postgresql", "mysql", "rest", "api", "git",
            "docker", "linux", "aws", "gcp"
        ],
        "bonus_skills": [
            "celery", "redis", "graphql", "kubernetes", "ci/cd", "pytest", "typescript",
            "aws lambda", "nginx", "gunicorn"
        ],
        "experience_indicators": [
            "architect", "lead", "deployed", "scaled", "migrated", "optimized",
            "pipeline", "orchestrated"
        ]
    },
    "Data Scientist / ML Engineer": {
        "core_skills": [
            "python", "pandas", "numpy", "scikit-learn", "sql", "machine learning",
            "statistics", "matplotlib", "seaborn", "jupyter"
        ],
        "bonus_skills": [
            "tensorflow", "pytorch", "keras", "nlp", "computer vision", "spacy",
            "huggingface", "pyspark", "hadoop", "aws sagemaker", "mlflow", "databricks", "deep learning"
        ],
        "experience_indicators": [
            "model", "trained", "deployed", "pipeline", "ab testing", "predictive",
            "accuracy", "optimization", "productionized"
        ]
    },
    "Frontend Developer": {
        "core_skills": [
            "javascript", "typescript", "html", "css", "react", "vue", "angular",
            "git", "responsive design", "ui/ux", "dom", "rest"
        ],
        "bonus_skills": [
            "next.js", "nuxt", "redux", "jest", "cypress", "webpack", "vite", "sass", 
            "tailwind", "accessibility", "seo"
        ],
        "experience_indicators": [
            "component", "state management", "accessibility", "optimization", 
            "lighthouse", "rendered", "interactive"
        ]
    },
    "Backend Developer": {
        "core_skills": [
            "python", "java", "c#", "go", "node.js", "ruby", "sql", "nosql",
            "rest", "api", "git", "linux", "docker"
        ],
        "bonus_skills": [
            "microservices", "kubernetes", "redis", "kafka", "rabbitmq", "graphql", 
            "elasticsearch", "grpc", "ci/cd", "terraform", "system design"
        ],
        "experience_indicators": [
            "throughput", "latency", "distributed", "scaled", "microservices", "api design", 
            "concurrency", "database optimization"
        ]
    },
    "DevOps / Cloud Engineer": {
        "core_skills": [
            "linux", "bash", "python", "docker", "kubernetes", "aws", "azure", "gcp",
            "git", "ci/cd", "jenkins", "github actions", "terraform"
        ],
        "bonus_skills": [
            "ansible", "prometheus", "grafana", "elk", "datadog", "helm", "argocd",
            "cloudformation", "site reliability", "security"
        ],
        "experience_indicators": [
            "automated", "provisioned", "migrated", "orchestrated", "monitoring",
            "uptime", "infrastructure as code", "iac"
        ]
    }
}

def detect_domain(text_keywords):
    """
    Given a set or list of keywords from a Job Description,
    attempts to identify the most likely Job Domain.
    """
    if not text_keywords:
        return "General Software Engineering"
        
    text_lower = {k.lower() for k in text_keywords}
    
    domain_scores = {}
    for domain_name, domain_data in JOB_DOMAINS.items():
        score = 0
        core_set = set(domain_data["core_skills"])
        bonus_set = set(domain_data["bonus_skills"])
        
        # 2 points for a core skill, 3 points for a bonus skill
        score += len(text_lower.intersection(core_set)) * 2
        score += len(text_lower.intersection(bonus_set)) * 3
        
        domain_scores[domain_name] = score
        
    best_domain = max(domain_scores, key=domain_scores.get)
    
    # Require at least some relevant keywords to classify it, otherwise generic
    if domain_scores[best_domain] < 4:
        return "General Software Engineering"
        
    return best_domain

def analyze_against_domain(resume_keywords, domain_name):
    """
    Analyzes the resume keywords against the detected domain standards.
    Returns a dict with domain alignment score and suggestions.
    """
    if domain_name not in JOB_DOMAINS:
        return {
            "domain_score": 0,
            "missing_core": [],
            "found_bonus": []
        }
        
    domain_data = JOB_DOMAINS[domain_name]
    res_lower = {k.lower() for k in resume_keywords}
    
    core_set = set(domain_data["core_skills"])
    bonus_set = set(domain_data["bonus_skills"])
    exp_set = set(domain_data["experience_indicators"])
    
    # Find what they have and what they are missing
    found_core = res_lower.intersection(core_set)
    missing_core = core_set.difference(res_lower)
    
    found_bonus = res_lower.intersection(bonus_set)
    found_exp = res_lower.intersection(exp_set)
    
    # Calculate a custom sub-score for domain readiness (max 100)
    # E.g., having 50% of the core skills is base, bonus skills add up
    core_percentage = len(found_core) / len(core_set) if core_set else 0
    base_domain = core_percentage * 70  # up to 70 pts from core
    
    # Up to 30 pts from bonus/exp (each gives 3 pts, cap at 30)
    bonus_pts = min(30, (len(found_bonus) + len(found_exp)) * 3)
    
    domain_score = min(100.0, base_domain + bonus_pts)
    
    return {
        "domain_score": round(domain_score, 2),
        "missing_core": list(missing_core),
        "found_bonus": list(found_bonus),
        "found_exp": list(found_exp)
    }
