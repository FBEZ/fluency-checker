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
   

class TwoSentenceSplitterIgnoringCode(MarkdownSplitter):
    """
    Splits markdown text into two-sentence chunks, ignoring text inside
    triple-backtick code fences.
    """
    
    CODE_BLOCK_RE = re.compile(r"```.*?\n.*?```", re.DOTALL)
    
    def split_text(self, text: str) -> List[str]:
        # Step 1: Identify code blocks
        code_blocks = {m.span(): m.group() for m in self.CODE_BLOCK_RE.finditer(text)}
        
        # Step 2: Mask code blocks with placeholders to avoid splitting
        masked_text = text
        placeholders = {}
        for i, (span, block) in enumerate(code_blocks.items()):
            placeholder = f"__CODE_BLOCK_{i}__"
            placeholders[placeholder] = block
            start, end = span
            masked_text = masked_text[:start] + placeholder + masked_text[end:]
        
        # Step 3: Split masked text into sentences
        sentences = sent_tokenize(masked_text)
        
        # Step 4: Combine sentences into 2-sentence chunks
        chunks = []
        for i in range(0, len(sentences), 2):
            chunk = " ".join(sentences[i:i+2])
            # Restore code blocks
            for placeholder, block in placeholders.items():
                chunk = chunk.replace(placeholder, block)
            chunks.append(chunk.strip())
        
        return chunks
