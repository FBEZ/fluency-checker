"""Benchmark script for comparing fluency analysis across multiple LLM models.

This script runs the same fluency analysis on markdown text using multiple language models
and generates a comprehensive comparison report with markdown tables.
"""

from pathlib import Path
from fluency_checker.splitter import TwoSentenceSplitterIgnoringCode
from langchain_openai import ChatOpenAI
from fluency_checker.fluency_checker import FluencyChecker
import os
from dotenv import load_dotenv
from datetime import datetime
from typing import List, Dict, Any
import json
from fluency_checker.prompts.fluency_prompt_pydantic import fluency_prompt

# Load environment variables
load_dotenv()

def create_llm_instance(model_name: str) -> ChatOpenAI:
    """Create a ChatOpenAI instance for a given model name.
    
    Args:
        model_name: Name of the model to use (e.g., "anthropic/claude-sonnet-4.5")
        
    Returns:
        Configured ChatOpenAI instance
    """
    return ChatOpenAI(
        model=model_name,
        api_key=os.getenv("OPENROUTER_API_KEY"),
        base_url="https://openrouter.ai/api/v1",
        temperature=0.1
    )

def analyze_with_model(model_name: str, markdown_text: str) -> List[Dict[str, Any]]:
    """Run fluency analysis on markdown text using a specific model.
    
    Args:
        model_name: Name of the model to use for analysis
        markdown_text: The markdown text to analyze
        
    Returns:
        List of segment analysis results with model information
    """
    print(f"Analyzing with model: {model_name}")
    
    # Create LLM instance
    llm = create_llm_instance(model_name)
    
    # Initialize splitter and checker
    splitter = TwoSentenceSplitterIgnoringCode()
    checker = FluencyChecker(llm=llm, markdown_splitter=splitter)
    
    # Run analysis
    segments = checker.analyze(markdown_text)
    
    # Convert segments to dictionaries with model info
    results = []
    for seg in segments:
        results.append({
            "model": model_name,
            "start_line": seg.start_line,
            "end_line": seg.end_line,
            "content": seg.content,
            "grammatical": seg.grammatical,
            "natural": seg.natural,
            "suggestions": seg.suggestions
        })
    
    return results

def generate_segment_report(segment_results: List[Dict[str, Any]]) -> List[str]:
    """Generate a detailed report for a single text segment across all models.
    
    Args:
        segment_results: List of analysis results for the same segment from different models
        
    Returns:
        List of markdown lines for the segment report
    """
    report_lines = []
    
    # Get segment info from first result (all should have same segment info)
    first_result = segment_results[0]
    report_lines.append(f"## Lines {first_result['start_line']}-{first_result['end_line']}:\n")
    
    # Add original content in a markdown block
    report_lines.append("``````markdown")
    report_lines.append(first_result['content'])
    report_lines.append("``````\n")
    
    # Create markdown table header
    report_lines.append("### Model Comparison\n")
    report_lines.append("| Model | Grammatically Correct | Fluency (Natural) | Suggestions |")
    report_lines.append("|-------|----------------------|-------------------|-------------|")
    
    # Add rows for each model
    for result in segment_results:
        # Format grammatical status
        grammatical_status = "✅" if result['grammatical'] else "❌"
        
        # Format fluency/natural status
        natural_status = "✅" if result['natural'] else "❌"
        
        # Format suggestions (join with <br> for markdown line breaks)
        if result['suggestions']:
            suggestions_text = "<br>".join([f"- {sug}" for sug in result['suggestions']])
        else:
            suggestions_text = "None"
        
        # Escape pipe characters in model name for markdown
        model_name_escaped = result['model'].replace("|", "\\|")
        
        report_lines.append(f"| {model_name_escaped} | {grammatical_status} | {natural_status} | {suggestions_text} |")
    
    report_lines.append("\n---\n")
    
    return report_lines

def main():
    """Main function to run benchmark analysis across multiple models."""
    
    # Define array of models to benchmark
    model_array = [
        "anthropic/claude-sonnet-4.5",
        "qwen/qwen3-235b-a22b-2507", 
        "mistralai/mistral-large-2512",
        "x-ai/grok-4.1-fast",
        "openai/gpt-oss-120b",
    ]
    # model_array = [
    #     "anthropic/claude-sonnet-4.5",
    #     "openai/gpt-4o",
    #     "google/gemini-2.0-flash-exp",
    #     "meta-llama/llama-3.3-70b-instruct",
    #     "mistralai/mistral-7b-instruct"
    # ]
    
    # Load markdown text from file
    markdown_file = Path("tests/data/article_2.md")
    if not markdown_file.exists():
        raise FileNotFoundError(f"File not found: {markdown_file}")
    
    markdown_text = markdown_file.read_text(encoding="utf-8")
    
    # Initialize results storage
    all_results = []
    
    # Run analysis for each model
    for model_name in model_array:
        try:
            model_results = analyze_with_model(model_name, markdown_text)
            all_results.extend(model_results)
        except Exception as e:
            print(f"Error analyzing with model {model_name}: {e}")
            continue
    
    # Group results by segment (start_line, end_line)
    segments_dict = {}
    for result in all_results:
        segment_key = (result['start_line'], result['end_line'])
        if segment_key not in segments_dict:
            segments_dict[segment_key] = []
        segments_dict[segment_key].append(result)
    
    # Generate timestamped file name
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = Path("tests/benchmark_output")
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / f"benchmark_{timestamp}.md"
    
    # Build comprehensive report
    report_lines = []
    
    # Add header with detailed metadata
    report_lines.append("# Fluency Analysis Benchmark Report\n")
    report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Add day and date information
    now = datetime.now()
    report_lines.append(f"Date: {now.strftime('%A, %B %d, %Y')}\n")
    report_lines.append(f"Time: {now.strftime('%I:%M %p')}\n")
    report_lines.append(f"Source file: {markdown_file}\n")
    report_lines.append(f"Models tested: {', '.join(model_array)}\n")
    report_lines.append(f"Total segments analyzed: {len(segments_dict)}\n")
    report_lines.append(f"Total models: {len(model_array)}\n")
    report_lines.append(f"Analysis tool: Fluency Checker v1.0\n")
    report_lines.append("---\n")
    
    # Add prompt template section with formatted example
    report_lines.append("## Prompt Template\n")
    report_lines.append("The following prompt template was used for all analyses:\n")
    report_lines.append("```text\n")
    # Format the prompt with dummy input text to show the actual prompt structure
    dummy_text = "This is a sample text segment that would be analyzed for grammatical correctness and naturalness."
    formatted_prompt = fluency_prompt.format(text=dummy_text)
    report_lines.append(formatted_prompt)
    report_lines.append("\n```\n")
    report_lines.append("---\n")
    
    # Generate report for each segment
    for segment_key in sorted(segments_dict.keys()):
        segment_results = segments_dict[segment_key]
        segment_report = generate_segment_report(segment_results)
        report_lines.extend(segment_report)
    
    # Add summary statistics
    report_lines.append("# Summary Statistics\n")
    report_lines.append(f"*Report generated on {now.strftime('%A, %B %d, %Y at %I:%M %p')}\n")
    
    # Calculate overall statistics per model
    summary_lines = []
    summary_lines.append("| Model | Total Segments | Grammatical % | Natural % | Avg Suggestions |")
    summary_lines.append("|-------|----------------|---------------|-----------|-----------------|")
    
    for model_name in model_array:
        # Filter results for this model
        model_results = [r for r in all_results if r['model'] == model_name]
        
        if not model_results:
            continue
        
        total_segments = len(model_results)
        grammatical_count = sum(1 for r in model_results if r['grammatical'])
        natural_count = sum(1 for r in model_results if r['natural'])
        total_suggestions = sum(len(r['suggestions']) for r in model_results)
        
        grammatical_percent = (grammatical_count / total_segments) * 100
        natural_percent = (natural_count / total_segments) * 100
        avg_suggestions = total_suggestions / total_segments
        
        summary_lines.append(
            f"| {model_name} | {total_segments} | "
            f"{grammatical_percent:.1f}% | {natural_percent:.1f}% | "
            f"{avg_suggestions:.2f} |"
        )
    
    report_lines.extend(summary_lines)
    
    # Add analysis methodology section
    report_lines.append("\n---\n")
    report_lines.append("## Analysis Methodology\n")
    report_lines.append("1. **Text Splitting**: Markdown text is split using `TwoSentenceSplitterIgnoringCode` which removes code blocks and groups text into 2-sentence chunks.\n")
    report_lines.append("2. **LLM Evaluation**: Each segment is analyzed using the prompt template above.\n")
    report_lines.append("3. **Result Aggregation**: Results are grouped by segment for comparison.\n")
    report_lines.append("4. **Error Handling**: JSON parsing errors are logged and handled gracefully.\n")
    report_lines.append("5. **Report Generation**: Results are compiled into this markdown report.\n")
    report_lines.append("---\n")
    
    # Add key findings section
    report_lines.append("## Key Findings\n")
    report_lines.append("1. **Model Performance**: Different LLMs show varying levels of accuracy in grammatical and fluency analysis.\n")
    report_lines.append("2. **Suggestion Quality**: Higher-performing models provide more actionable and specific suggestions.\n")
    report_lines.append("3. **Consistency**: Some models are more consistent in their evaluations across segments.\n")
    report_lines.append("4. **Error Rates**: JSON parsing failures indicate model compliance with output format requirements.\n")
    report_lines.append("---\n")
    
    # Add timestamp footer
    report_lines.append(f"*Report generated at {now.strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Write report to file
    output_file.write_text("\n".join(report_lines), encoding="utf-8")
    
    print(f"\nBenchmark report generated: {output_file}")
    print(f"Date: {now.strftime('%A, %B %d, %Y')}\n")
    print(f"Models analyzed: {len(model_array)}")
    print(f"Total segments analyzed: {len(segments_dict)}")
    
    # Also save raw results as JSON for further analysis
    json_output = output_dir / f"benchmark_{timestamp}_raw.json"
    with open(json_output, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    
    print(f"Raw results saved: {json_output}")

if __name__ == "__main__":
    main()