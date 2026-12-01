def summarize_text(text):
    """
    Placeholder for an AI provider integration.
    This local version returns a simple extractive preview and does not call an AI model.
    """
    clean = " ".join(text.split())
    if not clean:
        return "There is no text to summarize."
    sentences = clean.replace("! ", ". ").replace("? ", ". ").split(". ")
    return ". ".join(sentences[:3]).strip()[:700]
