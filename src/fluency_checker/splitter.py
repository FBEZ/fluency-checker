from typing import Protocol, List
from langchain_text_splitters import MarkdownHeaderTextSplitter
import nltk, re
# Make sure the punkt tokenizer is downloaded
nltk.download("punkt_tab")
from nltk.tokenize import sent_tokenize


class MarkdownSplitter(Protocol):
    """Protocol for splitting markdown text into segments."""
    
    def split_text(self, text: str) -> List[str]:
        ...


class StringMarkdownHeaderTextSplitter(MarkdownHeaderTextSplitter):
    def split_text(self, text: str) -> List[str]:
        # Get original documents with headers preserved
        documents = super().split_text(text)
        
        # Reconstruct: header + content for each chunk
        result = []
        for doc in documents:
            content = doc.page_content.strip()
            
            # Check if metadata has headers (skip next() - safe check)
            if doc.metadata:
                # Get first available header from metadata
                header_key = next(iter(doc.metadata.keys()), None)
                if header_key:
                    header_value = doc.metadata[header_key]
                    full_chunk = f"{header_key} {header_value}\n\n{content}"
                    result.append(full_chunk)
                    continue
            
            # No headers - just return content (first document case)
            result.append(content)
        
        return result
   



class TwoSentenceSplitterIgnoringCode:
    """
    Removes fenced code blocks from markdown and splits the remaining text
    into two-sentence chunks.
    """

    FENCE_RE = re.compile(r'^[ \t]*```')   # matches ``` fences

    def split_text(self, text: str) -> List[str]:
        # ---------- 1. Remove fenced code blocks ----------
        lines = text.splitlines()
        cleaned = []
        inside_code = False

        for line in lines:
            if self.FENCE_RE.match(line):
                inside_code = not inside_code
                continue
            if not inside_code:
                cleaned.append(line)

        cleaned_text = "\n".join(cleaned)

        # ---------- 2. Sentence splitting ----------
        sentences = sent_tokenize(cleaned_text)

        # ---------- 3. Group sentences into pairs ----------
        chunks = []
        for i in range(0, len(sentences), 2):
            group = " ".join(sentences[i:i+2]).strip()
            if group:
                chunks.append(group)

        return chunks