from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate

from fluency_checker.models import FluencySegmentBase

parser = PydanticOutputParser(pydantic_object=FluencySegmentBase)

fluency_prompt = PromptTemplate(
    template="""
You are a technical writer with a professional yet approachable tone.

Given the following text:

{text}

Follow these instructions exactly:

* Provide suggestions **only** for improving language, grammar, or style.
* Do **not** add comments if the text is already fluent and grammatically correct.
* Focus on language improvements; do **not** modify content.

Output the json only. 

{format_instructions}
""",
    input_variables=["text"],
    partial_variables={"format_instructions": parser.get_format_instructions()},
)

print(parser.get_format_instructions())