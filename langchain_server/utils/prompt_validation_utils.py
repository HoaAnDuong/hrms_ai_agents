import re
from typing import List, Dict, Tuple

def find_brace_issues(template_after_py_format: str) -> List[str]:
    """
    Scans a string (assumed to be after Python's .format() has run)
    for brace patterns that might cause issues with Langchain's template parsing.
    Langchain expects {{ and }} for literal braces. Single unescaped braces
    will be treated as template variables.
    """
    issues = []
    # Regex to find single unescaped braces not part of {{ or }}
    # Negative lookbehind and lookahead are used:
    # (?<!\{) - not preceded by {
    # \{        - a single {
    # (?![{])  - not followed by {
    # Similarly for }
    
    # Find single '{' not part of '{{'
    for match in re.finditer(r"(?<!\{)\{(?![{])", template_after_py_format):
        start, end = match.span()
        context_window = max(0, start - 20)
        issues.append(
            f"Potential Langchain template variable issue: Single '{{' found at char {start}. "
            f"Context: '...{template_after_py_format[context_window:start]}[[[{{]]]{template_after_py_format[end:end+20]}...'. "
            f"If this is meant to be a literal brace for the LLM, it should be '{{{{' in the original Python string that uses .format()."
        )
        
    # Find single '}' not part of '}}'
    for match in re.finditer(r"(?<!\})\}(?![}])", template_after_py_format):
        start, end = match.span()
        context_window = max(0, start - 20)
        issues.append(
            f"Potential Langchain template variable issue: Single '}}' found at char {start}. "
            f"Context: '...{template_after_py_format[context_window:start]}[[[}}]]]{template_after_py_format[end:end+20]}...'. "
            f"If this is meant to be a literal brace for the LLM, it should be '}}}}' in the original Python string that uses .format()."
        )
    return issues

def validate_prompt_template_braces(
    raw_template_string: str,
    python_format_vars: Dict[str, str] = None
) -> List[str]:
    """
    Validates a prompt template string for common brace escaping issues
    when it's intended to be used with both Python's .format() and
    Langchain's templating.

    Args:
        raw_template_string: The original Python string for the prompt.
        python_format_vars: A dictionary of dummy values for placeholders
                            that Python's .format() will fill.
                            E.g., {"tool_descriptions": "dummy_tools"}

    Returns:
        A list of strings describing potential issues found. Empty if no issues.
    """
    if python_format_vars is None:
        python_format_vars = {}

    # 1. Check for Python .format() errors first
    try:
        string_after_py_format = raw_template_string.format(**python_format_vars)
    except ValueError as e:
        if "Single '}' encountered in format string" in str(e) or \
           "Single '{' encountered in format string" in str(e):
            return [
                f"Python .format() error: {str(e)}. "
                "This means a single brace was found that Python tried to interpret. "
                "All literal braces in the raw template string (intended for the LLM) "
                "must be doubled (e.g., '{{' or '}}') to escape Python's .format()."
            ]
        else:
            return [f"Unexpected Python .format() error: {str(e)}"]
    except KeyError as e:
        return [
            f"Python .format() KeyError: {str(e)}. "
            f"A placeholder like '{{{e.args[0]}}}' was in the raw template but not provided in python_format_vars."
        ]

    # 2. Check the resulting string for Langchain template issues
    langchain_issues = find_brace_issues(string_after_py_format)
    
    if langchain_issues:
        langchain_issues.insert(0, 
            "After Python .format(), the following issues were found that could affect Langchain templating:"
        )
    return langchain_issues

if __name__ == '__main__':
    # Example Usage:
    
    # Correctly escaped for both Python .format and Langchain literal
    # Python .format sees {py_var} and {{literal_brace}}
    # Langchain then sees literal_brace and {lc_var}
    good_template = """Hello {py_var}. This is a JSON example for the LLM: {{{{ "key": "{{value_for_llm}}" }}}}. Another literal: {{literal}}."""
    
    # Incorrect: Single brace for LLM example, will fail Python .format
    bad_py_format_template = """Hello {py_var}. JSON: { "key": "value" }."""
    
    # Incorrect: Python .format is fine, but Langchain will see {key} as a variable
    bad_lc_template_after_py_format = """Hello dummy_py_var. JSON: { "key": "value" }."""
    
    # Correct for Python .format, and Langchain sees literal {key: value}
    # This is what we aim for if JSON is literal for LLM
    good_for_lc_literal_json = """Hello {py_var}. JSON: {{ "key": "value" }}. This is {{literal}}."""


    print("--- Testing good_template ---")
    issues = validate_prompt_template_braces(good_template, {"py_var": "World"})
    if issues:
        for issue in issues: print(issue)
    else:
        print("No issues found in good_template.")
    # Expected: No issues. Python .format makes it:
    # "Hello World. This is a JSON example for the LLM: {{ "key": "{value_for_llm}}" }}. Another literal: {literal}."
    # Langchain then correctly sees {value_for_llm} as a variable, and { "key": ... } and {literal} as literals.

    print("\n--- Testing bad_py_format_template ---")
    issues = validate_prompt_template_braces(bad_py_format_template, {"py_var": "World"})
    for issue in issues: print(issue)
    # Expected: Python .format() error: Single '{' or '}' encountered...

    print("\n--- Testing bad_lc_template_after_py_format (simulating string after .format) ---")
    # This test is a bit artificial as validate_prompt_template_braces expects the raw template
    # We directly test find_brace_issues for this case:
    issues = find_brace_issues(bad_lc_template_after_py_format)
    if issues:
        for issue in issues: print(issue)
    else:
        print("No issues found in bad_lc_template_after_py_format by find_brace_issues.")
    # Expected: Potential Langchain template variable issue: Single '{' found... for "key"
    #           Potential Langchain template variable issue: Single '}' found...

    print("\n--- Testing good_for_lc_literal_json ---")
    issues = validate_prompt_template_braces(good_for_lc_literal_json, {"py_var": "World"})
    if issues:
        for issue in issues: print(issue)
    else:
        print("No issues found in good_for_lc_literal_json.")
    # Expected: No issues. Python .format makes it:
    # "Hello World. JSON: { "key": "value" }. This is {literal}."
    # Langchain sees { "key": "value" } and {literal} as literals.
    
    # Test case from the project
    project_template_snippet = """
      "input": {{{{ "mode": "qa", "input_message": "The specific question for the sub-agent to answer...", "execute_plan_flag": true_or_false, "chain_of_action_input": [{{{{...plan steps for the sub-agent to execute before answering...}}}}] }}}}
    """
    print("\n--- Testing project_template_snippet (quadruple for .format then Langchain literal {{...}}) ---")
    # This snippet itself is not a full .format template, so we test its intended form after .format
    # If the original Python string was `"""... {{{{ ... {{{{...}}}} ... }}}} ..."""`
    # After .format(), it becomes `"""... {{ ... {{...}} ... }} ..."""`
    # Langchain should then see this as `"""... { ... {...} ... } ..."""`
    # The `find_brace_issues` should find no single unescaped braces here.
    string_for_langchain = project_template_snippet.replace("{{{{", "{{").replace("}}}}", "}}") # Simulate .format() effect
    issues = find_brace_issues(string_for_langchain)
    if issues:
        for issue in issues: print(issue)
    else:
        print("No issues found in processed project_template_snippet for Langchain.")

    # Test the problematic case from Langchain error: 'Input to ChatPromptTemplate is missing variables {\' "type"\', ...}'
    # This means Langchain received something like: '... { "type": ... } ...'
    problematic_string_for_langchain = """ "input": { "mode": "plan", "input_message": "..." } """
    print("\n--- Testing problematic_string_for_langchain (simulating what Langchain saw) ---")
    issues = find_brace_issues(problematic_string_for_langchain)
    for issue in issues: print(issue)
    # Expected: find_brace_issues should report single '{' and '}'