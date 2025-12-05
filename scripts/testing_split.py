from pathlib import Path
from fluency_checker.splitter import TwoSentenceSplitterIgnoringCode

# Initialize a Markdown splitter
splitter = TwoSentenceSplitterIgnoringCode()

# Load markdown text from file
markdown_file = Path("tests/data/article_1.md")
if not markdown_file.exists():
    raise FileNotFoundError(f"File not found: {markdown_file}")

markdown_text = markdown_file.read_text(encoding="utf-8")

segments = splitter.split_text(markdown_text)

for seg in segments:
    print("\n"*2)
    print("-"*20)
    print("-"*20)
    print("\n"*2)
    print(seg)
