"""Fluency Checker module for evaluating grammatical correctness and naturalness of markdown text.

This module provides the FluencyChecker class which uses Language Models (LLMs) to analyze
text segments for grammatical errors and unnatural phrasing, providing suggestions for improvement.
"""

from typing import List, Union
from langchain_core.language_models import BaseLanguageModel
from .splitter import MarkdownSplitter
from .prompts.fluency_prompt_pydantic import fluency_prompt
from .models import FluencySegment
import json, re
import logging

# Set up logger for this module
logger = logging.getLogger(__name__)

class FluencyChecker:
    """Checks fluency of markdown text using an LLM.
    
    This class provides functionality to analyze the grammatical correctness and naturalness
    of markdown text segments using a language model. It splits markdown text into manageable
    segments, evaluates each segment for fluency, and returns detailed analysis results.
    
    Attributes:
        llm: The language model used for fluency analysis.
        splitter: The markdown splitter used to divide text into segments.
    """

    def __init__(self, llm: BaseLanguageModel, markdown_splitter: MarkdownSplitter):
        """Initializes the FluencyChecker with an LLM and markdown splitter.
        
        Args:
            llm: Language model instance for evaluating text fluency.
            markdown_splitter: Splitter instance for dividing markdown text into segments.
        """
        self.llm = llm
        self.splitter = markdown_splitter

    def analyze(self, input_data: Union[str, "Path"]) -> List[FluencySegment]:
        """Analyze the fluency of markdown text from a file or string.

        This method reads the input (either a file path or raw text), splits it into
        segments, and evaluates the fluency of each segment using an LLM.

        Args:
            input_data: Markdown file path or text content. If the string contains
                newlines, it's treated as raw text; otherwise, it's treated as a file path.

        Returns:
            A list of FluencySegment objects containing the analysis results for each
            text segment, including fluency scores and suggestions.

        Raises:
            FileNotFoundError: If input_data is a file path and the file doesn't exist.
            IOError: If there's an error reading the file.
        """
        # Determine if input is raw text or a file path based on presence of newlines
        if isinstance(input_data, str) and "\n" in input_data:
            text = input_data
        else:
            # Treat as filename and read file content
            with open(input_data, "r", encoding="utf-8") as f:
                text = f.read()

        # Split text into segments using the markdown splitter
        segments = self.splitter.split_text(text)
        analyzed_segments: List[FluencySegment] = []

        current_line = 1
        for segment in segments:
            # Calculate number of lines in this segment (including the last line)
            num_lines = segment.count("\n") + 1
            
            # Analyze the segment using LLM
            result = self._analyze_segment(segment)
            
            # Create FluencySegment object with analysis results
            analyzed_segments.append(
                FluencySegment(
                    start_line=current_line,
                    end_line=current_line + num_lines - 1,
                    content=segment,
                    grammatical=result["grammatical"],
                    natural=result["natural"],
                    suggestions=result["suggestions"]
                )
            )
            # Update line counter for next segment
            current_line += num_lines

        return analyzed_segments
    
    def _sanitize_llm_json_output(self, text: str) -> str:
        """Sanitize LLM JSON output by removing markdown code fences.
        
        LLMs often return JSON wrapped in markdown code blocks (```json ... ```).
        This method removes those fences to extract clean JSON.
        
        Args:
            text: Raw text output from LLM, potentially containing markdown fences.
            
        Returns:
            Cleaned text with markdown fences removed.
        """
        # Remove opening ```json fence (with optional language specifier)
        fenced = re.sub(r"^```[\w]*\n", "", text.strip())
        # Remove closing ``` fence
        fenced = re.sub(r"\n```$", "", fenced)
        return fenced.strip()

    def _analyze_segment(self, text: str) -> dict:
        """Evaluate the fluency of a single text segment using LLM.
        
        This method sends the text segment to the LLM with a fluency evaluation prompt,
        parses the JSON response, and returns structured analysis results.
        
        Args:
            text: The text segment to analyze for fluency.
            
        Returns:
            A dictionary containing:
                grammatical: Boolean indicating if the text is grammatically correct.
                natural: Boolean indicating if the text sounds natural/native.
                suggestions: List of improvement suggestions for the text.
                
        Raises:
            json.JSONDecodeError: If the LLM response cannot be parsed as JSON
                (handled gracefully with fallback values).
        """
        # Format the prompt with the text segment
        prompt_str = fluency_prompt.format(text=text)
        
        # Invoke the LLM with the formatted prompt
        response = self.llm.invoke(prompt_str)

        # Extract content from response (handles both chat and completion models)
        # `response` may contain:
        #   - `response.content`     (Chat model)
        #   - direct string          (Completion model)
        content = getattr(response, "content", response)
        
        # Sanitize the response to remove markdown code fences
        content = self._sanitize_llm_json_output(content)
        
        try:
            # Attempt to parse the LLM response as JSON
            parsed = json.loads(content)
        except json.JSONDecodeError as e:
            # Log the parsing failure with details
            logger.warning(
                f"Failed to parse LLM response as JSON. "
                f"Error: {e}. "
                f"Raw content (first 200 chars): {content[:200]}..."
            )
            # If LLM returns invalid JSON, degrade gracefully with default values
            parsed = {
                "grammatical": False,
                "natural": False,
                "suggestions": ["parsing-error"],
                "raw": content
            }

        # Ensure all required fields exist with proper types
        return {
            "grammatical": bool(parsed.get("grammatical", False)),
            "natural": bool(parsed.get("natural", False)),
            "suggestions": list(parsed.get("suggestions", [])),
            "raw": content
        }
