import re
import unicodedata
import urllib.parse

class InputNormalizer:
    """
    Normalizes raw inputs to expose underlying structure.
    Handles case, whitespace, unicode variations, encoding, etc.
    """
    def __init__(self):
        pass

    def normalize(self, text: str) -> str:
        """
        Main normalization pipeline.
        """
        if not isinstance(text, str):
            return ""

        # 1. URL Decoding (in case of encoded payloads)
        text = urllib.parse.unquote(text)

        # 2. Unicode Normalization (NFKC to handle strange unicode variants)
        text = unicodedata.normalize('NFKC', text)

        # 3. Lowercase
        text = text.lower()

        # 4. Collapse whitespace
        text = re.sub(r'\s+', ' ', text).strip()

        # 5. Remove excessive repeated characters (e.g., '!!!!' -> '!!')
        # Here we just collapse to max 2 repeats for simplicity
        text = re.sub(r'(.)\1{2,}', r'\1\1', text)

        return text
