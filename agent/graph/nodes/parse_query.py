from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from agent.graph.state import AgentState
from agent.prompts.query_parser import query_parser_prompt
from agent.config import env
import json
import logging
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Remove response_format to avoid the warning - we'll handle JSON parsing manually
llm = ChatOpenAI(
    api_key=env.OPENAI_API_KEY,
    model="gpt-4o",
    temperature=0  # Make responses more deterministic
)

async def parse_query(state: AgentState) -> AgentState:
    logger.info(f"Parsing query: {state['query']}")
    try:
        # Create the prompt
        prompt_text = query_parser_prompt.format(query=state["query"])
        messages = [HumanMessage(content=prompt_text)]
        
        response = await llm.ainvoke(messages)
        content = response.content.strip()
        logger.info(f"LLM raw response: {content}")

        # Clean up the response to extract JSON
        content = clean_json_response(content)
        logger.info(f"Cleaned response: {content}")

        # Parse the JSON
        parsed = json.loads(content)
        logger.info(f"Parsed JSON: {parsed}")

        # Check for error field in response
        if parsed.get("error"):
            logger.info(f"Parsed error from LLM: {parsed['error']}")
            return {"errors": [parsed["error"]], "parsed_query": None}

        # Validate required fields
        if not parsed.get("origin") or not parsed.get("destination"):
            return {"errors": ["Origin and destination are required"], "parsed_query": None}

        return {"parsed_query": parsed, "errors": []}

    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error: {str(e)}, content: {content}")
        return {"errors": [f"Failed to parse response. Please try again."], "parsed_query": None}
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return {"errors": [f"Parse query failed: {str(e)}"], "parsed_query": None}

def clean_json_response(content: str) -> str:
    """Extract and clean JSON from LLM response"""
    
    # Remove markdown code blocks
    if "```json" in content:
        # Extract content between ```json and ```
        match = re.search(r'```json\s*(.*?)\s*```', content, re.DOTALL)
        if match:
            content = match.group(1).strip()
    elif "```" in content:
        # Extract content between generic ```
        match = re.search(r'```\s*(.*?)\s*```', content, re.DOTALL)
        if match:
            content = match.group(1).strip()
    
    # Remove any leading/trailing whitespace
    content = content.strip()
    
    # If the content doesn't look like JSON, try to find JSON within it
    if not (content.startswith('{') and content.endswith('}')):
        # Look for JSON object within the text
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if json_match:
            content = json_match.group(0)
    
    # Remove any extra quotes around the entire JSON
    if content.startswith('"') and content.endswith('"'):
        content = content[1:-1]
        # Unescape internal quotes
        content = content.replace('\\"', '"')
    
    return content