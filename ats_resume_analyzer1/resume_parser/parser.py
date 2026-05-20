import pdfminer.high_level
import docx2txt
import re

def extract_text(file_path):
    """Extracts raw text from PDF or DOCX files."""
    if file_path.endswith(".pdf"):
        text = pdfminer.high_level.extract_text(file_path)
    elif file_path.endswith(".docx"):
        text = docx2txt.process(file_path)
    else:
        text = ""
    return text

def parse_resume(file_path):
    """
    Extracts text and attempts to parse it into sections.
    Returns the full text and a dictionary of sections.
    """
    text = extract_text(file_path)
    
    # Simple section detection using common resume headers
    sections = {
        "skills": "",
        "experience": "",
        "education": "",
        "projects": ""
    }
    
    # Convert to lowercase for easier matching, but keep original for extraction
    text_lower = text.lower()
    
    # Very basic section split logic finding headers
    headers = [
        ("skills", r'\n(?:technical\s*)?skills\b'),
        ("experience", r'\n(?:work\s*)?experience\b|\nemployment\b|\nwork\s*history\b'),
        ("education", r'\neducation\b|\nacademic\s*background\b'),
        ("projects", r'\n(?:personal\s*)?projects\b')
    ]
    
    # Find all match positions
    positions = []
    for section_name, pattern in headers:
        for match in re.finditer(pattern, text_lower):
            positions.append((match.start(), section_name))
            
    # Sort by position
    positions.sort()
    
    # Extract content between headers
    for i, (start_idx, section_name) in enumerate(positions):
        end_idx = positions[i+1][0] if i + 1 < len(positions) else len(text)
        # Add to existing section content (in case of multiple headers)
        sections[section_name] += text[start_idx:end_idx].strip() + "\n"
        
    return {
        "full_text": text,
        "sections": sections
    }

# Core keywords that represent standard resume sections
CORE_RESUME_SECTIONS = [
    r'\bskills\b',
    r'\btechnical\s*skills\b',
    r'\bexperience\b',
    r'\bwork\s*history\b',
    r'\bemployment\b',
    r'\beducation\b',
    r'\bacademic\s*background\b',
    r'\bprojects?\b',
]

SECONDARY_RESUME_SECTIONS = [
    r'\bsummary\b',
    r'\bobjective\b',
    r'\bcertifications?\b',
    r'\bachievements?\b',
    r'\binternships?\b',
    r'\bqualifications?\b',
    r'\bvolunteer\b',
    r'\blanguages?\b',
    r'\bprofile\b',
]

CONTACT_SIGNALS = [
    r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+[\.,][a-zA-Z]{2,}',   # email
    r'\b(?:\+\d{1,3}\s*)?\(?\d{3}\)?[\s.-]*\d{3}[\s.-]*\d{4}\b',  # US and international format
    r'\b(?:\+91\s*)?\d{10}\b',  # Indian format
    r'\+?\d[\d\s\-\.]{8,}\d'    # Fallback generic phone format
]

def is_resume(text, min_total_sections=4, min_core_sections=2):
    """
    Heuristically determines if the text looks like a resume.
    Returns (True, None) if it looks like a resume.
    Returns (False, reason) if it does NOT look like a resume.
    """
    if not text or len(text.strip()) < 100:
        return False, "The uploaded document appears to be empty or too short to be a resume."

    text_lower = text.lower()
    
    # Check core sections
    matched_core = sum(1 for pattern in CORE_RESUME_SECTIONS if re.search(pattern, text_lower))
    
    # Check secondary sections
    matched_secondary = sum(1 for pattern in SECONDARY_RESUME_SECTIONS if re.search(pattern, text_lower))
    
    total_matched = matched_core + matched_secondary

    # Check for at least one contact signal (email or phone)
    has_contact = any(re.search(p, text_lower) for p in CONTACT_SIGNALS)

    if matched_core < min_core_sections:
        return False, (
            f"The uploaded document does not appear to be a resume. "
            f"It lacks enough core resume sections (e.g., 'Experience', 'Education', 'Skills', 'Projects'). "
            f"Please upload a valid resume."
        )
        
    if total_matched < min_total_sections:
        return False, (
            f"The uploaded document does not look enough like a resume. "
            f"Found only {total_matched} recognizable section headers, needed {min_total_sections}. "
            f"Please ensure your resume includes standard headers."
        )

    if not has_contact:
        return False, (
            "The uploaded document does not contain a recognizable email or phone number. "
            "Please make sure your resume has your contact details."
        )

    return True, None