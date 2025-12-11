# Fluency Checker 

A Python tool that uses Language Models (LLMs) to analyze markdown articles for grammatical correctness and natural fluency. Perfect for technical writers, bloggers, and developers who want to polish their documentation!

## Features 

- **Grammar & Fluency Analysis**: Evaluates text segments for grammatical errors and unnatural phrasing
- **Smart Text Splitting**: Handles markdown formatting while preserving structure
- **Multiple LLM Support**: Works with any LangChain-compatible language model
- **Detailed Suggestions**: Provides actionable improvement recommendations
- **Line Number Tracking**: Maps analysis results back to original document positions

## Installation 

```bash
# Clone the repository
git clone https://github.com/yourusername/fluency-checker.git
cd fluency-checker

# Install using poetry
poetry install

# Or install with pip
pip install .
```

## Quick Start 

```python
from fluency_checker import FluencyChecker
from fluency_checker.splitter import TwoSentenceSplitterIgnoringCode
from langchain_openai import ChatOpenAI

# Initialize components
llm = ChatOpenAI(model="gpt-4", temperature=0)
splitter = TwoSentenceSplitterIgnoringCode()
checker = FluencyChecker(llm=llm, markdown_splitter=splitter)

# Analyze a markdown file or text
results = checker.analyze("path/to/your/article.md")
# OR
results = checker.analyze("# Your markdown\n\nSome content here...")

# View results
for segment in results:
    print(f"Lines {segment.start_line}-{segment.end_line}:")
    print(f"  Grammatical: {segment.grammatical}")
    print(f"  Natural: {segment.natural}")
    print(f"  Suggestions: {segment.suggestions}")
    print()
```

## Usage Examples 

### Basic File Analysis
```python
from fluency_checker import FluencyChecker
from fluency_checker.splitter import TwoSentenceSplitterIgnoringCode
from langchain_anthropic import ChatAnthropic

checker = FluencyChecker(
    llm=ChatAnthropic(model="claude-3-sonnet"),
    markdown_splitter=TwoSentenceSplitterIgnoringCode()
)

# Analyze an entire markdown file
segments = checker.analyze("blog_post.md")
```

### Custom Text Splitting
```python
from fluency_checker.splitter import StringMarkdownHeaderTextSplitter

# Use header-based splitting for structured documents
splitter = StringMarkdownHeaderTextSplitter(
    headers_to_split_on=[
        ("#", "Header 1"),
        ("##", "Header 2"),
        ("###", "Header 3"),
    ]
)

checker = FluencyChecker(llm=llm, markdown_splitter=splitter)
```

### Batch Processing
```python
import glob

# Process multiple markdown files
markdown_files = glob.glob("articles/*.md")

for file_path in markdown_files:
    print(f"Analyzing: {file_path}")
    results = checker.analyze(file_path)
    
    # Generate report
    grammatical_score = sum(1 for s in results if s.grammatical) / len(results)
    natural_score = sum(1 for s in results if s.natural) / len(results)
    
    print(f"  Grammar score: {grammatical_score:.1%}")
    print(f"  Fluency score: {natural_score:.1%}")
```

## API Reference 

### `FluencyChecker`

Main class for analyzing markdown text fluency.

```python
class FluencyChecker:
    def __init__(self, llm: BaseLanguageModel, markdown_splitter: MarkdownSplitter):
        """
        Args:
            llm: Language model instance (e.g., OpenAI, Anthropic, etc.)
            markdown_splitter: Text splitter implementing MarkdownSplitter protocol
        """
    
    def analyze(self, input_data: Union[str, Path]) -> List[FluencySegment]:
        """
        Analyze markdown text from file or string.
        
        Returns:
            List of FluencySegment objects with analysis results
        """
```

### `FluencySegment`

Analysis result container with Pydantic validation.

```python
class FluencySegment:
    start_line: int      # Starting line number in original document
    end_line: int        # Ending line number
    content: str         # Text segment content
    grammatical: bool    # Is the text grammatically correct?
    natural: bool       # Does the text sound natural/native?
    suggestions: List[str]  # Improvement suggestions
```

### Available Splitters

| Splitter | Description | Best For |
|----------|-------------|----------|
| `TwoSentenceSplitterIgnoringCode` | Ignores code blocks, splits into 2-sentence chunks | General articles with code snippets |
| `StringMarkdownHeaderTextSplitter` | Splits by markdown headers, preserves structure | Structured documents with clear sections |

## Configuration 

### Environment Variables
```bash
# For OpenAI models
export OPENAI_API_KEY="your-api-key"

# For Anthropic models
export ANTHROPIC_API_KEY="your-api-key"
```

### Custom Prompts
The tool uses a structured prompt to ensure consistent JSON output. You can customize the prompt in `src/fluency_checker/prompts/fluency_prompt_pydantic.py`.

## Benchmark Results 

Check out example benchmark reports in `tests/benchmark_output/` to see how different LLMs perform on sample articles.

## Contributing 🤝

Contributions are welcome! Here's how you can help:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License 

This project is licensed under the MIT License - see the LICENSE file for details.

## Support 

Found a bug or have a feature request? Please open an issue on GitHub!

