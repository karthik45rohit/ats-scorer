import spacy

try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    # If the model isn't downloaded, we can't do much here, but we'll try to handle it gracefully in the app
    nlp = None

def clean_text(text):
    """
    Cleans text by removing stopwords, punctuation, and lemmatizing.
    Returns a clean string, not a list of tokens.
    """
    if nlp is None or not text:
        return text.lower() if text else ""
        
    doc = nlp(text.lower())
    tokens = [token.lemma_ for token in doc if not token.is_stop and not token.is_punct and not token.is_space]
    return " ".join(tokens)

def extract_keywords(text):
    """
    Extracts important keywords (nouns, proper nouns) from text.
    Returns a set of lowercase keywords.
    """
    if nlp is None or not text:
        return set(text.lower().split()) if text else set()
        
    doc = nlp(text)
    # Extract nouns, proper nouns, and entities (ignoring some common noisy entities)
    keywords = set()
    
    for token in doc:
        if token.pos_ in ["NOUN", "PROPN"] and not token.is_stop and len(token.text) > 1:
            keywords.add(token.lemma_.lower())
            
    # Also add specific entities like ORG, PRODUCT, GPE
    for ent in doc.ents:
        if ent.label_ in ["ORG", "PRODUCT", "GPE", "PERSON"]:
            keywords.add(ent.text.lower())
            
    return keywords