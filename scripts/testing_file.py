from pathlib import Path
from fluency_checker.splitter import StringMarkdownHeaderTextSplitter
from langchain_openai import ChatOpenAI 
from fluency_checker.fluency_checker import FluencyChecker
import os
from dotenv import load_dotenv
from datetime import datetime

# Load .env (optional - set OPENROUTER_API_KEY)
load_dotenv()

model_name = "anthropic/claude-sonnet-4.5"

llm = ChatOpenAI(
    model=model_name,  # Free tier model
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    temperature=0.1
)

# Initialize a Markdown splitter
splitter = StringMarkdownHeaderTextSplitter(
    headers_to_split_on=[("#", "#"), ("##", "##"),("###", "###")],
    strip_headers=True
)

# Initialize the fluency checker
checker = FluencyChecker(llm=llm, markdown_splitter=splitter)

# Load markdown text from file
markdown_file = Path("tests/data/article_1.md")
if not markdown_file.exists():
    raise FileNotFoundError(f"File not found: {markdown_file}")

markdown_text = markdown_file.read_text(encoding="utf-8")

# Analyze the text
segments = checker.analyze(markdown_text)

# Print results
# Generate timestamped file name
time_stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
output_dir = Path("tests/output")
model_name = model_name.replace("/","_")
output_file = output_dir / f"{time_stamp}_{model_name}.md"

# Build report
report_lines = []

for seg in segments:
    report_lines.append(f"Lines {seg.start_line}-{seg.end_line}:\n")
    
    # Put original content in a markdown block
    report_lines.append("``````markdown") # To prevent double triple tick nesting
    report_lines.append(seg.content)
    report_lines.append("``````\n")
    
    # Add analysis below
    report_lines.append(f"- Grammatical: {'✅' if seg.grammatical else '❌'}")
    report_lines.append(f"- Natural: {'✅' if seg.natural else '❌'}")
    
    if seg.suggestions:
        report_lines.append("- Suggestions:")
        for sug in seg.suggestions:
            report_lines.append(f"  - {sug}")
    
    report_lines.append("\n---\n")

# Write report to file
output_file.write_text("\n".join(report_lines), encoding="utf-8")

print(f"Fluency report generated: {output_file}")