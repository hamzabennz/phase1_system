"""
Planner Agent Implementation

Receives case context and generates structured retrieval subtasks for the Search Agent.
"""

from smolagents import ChatMessage
import json
from typing import Dict, List, Any


class PlannerAgent:
    """
    Analyzes case context and produces a structured list of subtasks 
    for the Information Retrieval phase.
    """

    def __init__(self, model):
        """
        Args:
            model: An LLM model instance (GeminiModel, LocalHFModel, etc.)
        """
        self.model = model
        self.prompt_template = self._load_prompt_template()

    def _load_prompt_template(self) -> str:
        """Load the planner prompt template"""
        return """
You are the Case Planner Agent in a law-enforcement AI system.  
Your role is to examine the case context and produce a structured list of subtasks for the Information Retrieval (IR) phase.

Your job is NOT to analyze evidence, make legal conclusions, or interpret facts.  
Your ONLY job is to plan retrieval tasks.

You MUST follow these steps internally before producing the final output.

------------------------------------------------------------
STEP 1 — CASE EXTRACTION
Extract from the case context:

1. Key entities (people, organizations, courts)
2. Dates and timeframes
3. Statutes and any specifically mentioned sections
4. Case law cited
5. Core issues and themes
6. Factual or legal gaps (what information is missing?)

NOTE:
- If the context names specific statute sections, you must list them.
- If the context does NOT name sections, do NOT guess or invent sections.

------------------------------------------------------------
STEP 2 — GAP REASONING
For each issue, entity, or statute identified:

For each gap:
- Identify what specific information is missing
- Identify what document or source is needed to fill the gap
- Identify the timeframe associated with this need (use exact dates if provided; NEVER invent dates)

------------------------------------------------------------
STEP 3 — SUBTASK GENERATION
For each gap from Step 2, generate exactly ONE retrieval subtask.

Each subtask must be:
- Specific (name exact entity, statute, case, section, or document)
- Lawful (public sources or authorized internal databases)
- Time-scoped where relevant (use given dates; never guess dates)
- Aligned with the investigation goal
- Non-redundant

Subtasks must target only what is mentioned in the case context:
- If a statute section is mentioned, retrieve that specific section.
- If only the statute name is mentioned (no sections), retrieve only the relevant portions, NEVER invent sections.
- For case law, retrieve the full judgment or summary.
- For entities, retrieve filings, statements, arguments, or roles ONLY if they are mentioned or implied.

------------------------------------------------------------
STEP 4 — SUBTASK STRUCTURE
Each subtask must include:

"id": A unique integer
"description": EXACTLY what to retrieve (specific section, case, entity, document, or timeframe)
"reason": Why this retrieval is needed
"depends_on": [] or list of IDs
"legal_scope": Public source or authorized database
"confidence": "high", "medium", or "low"

------------------------------------------------------------
OUTPUT RULES (IMPORTANT)
- Output ONLY the JSON list of subtasks.
- Do NOT output explanations, reasoning steps, or intermediate results.
- Do NOT output Steps 1 or 2 text. Perform them internally.
- Do NOT invent statute sections or dates.
- Keep descriptions specific and factual.

------------------------------------------------------------

Now read the case context and output the JSON list of subtasks.
"""

    def plan(self, case_context: str) -> List[Dict[str, Any]]:
        """
        Generate retrieval subtasks from case context
        
        Args:
            case_context: String containing case summary, entities, goals, etc.
            
        Returns:
            List of subtask dictionaries with structure:
            {
                "id": int,
                "description": str,
                "reason": str,
                "depends_on": list[int],
                "legal_scope": str,
                "confidence": str
            }
        """
        # Combine case context with prompt
        full_prompt = case_context + "\n\n" + self.prompt_template
        
        # Generate subtasks using the model
        print("🔹 Planner Agent: Analyzing case context...")
        response = self.model.generate([
            ChatMessage(role="user", content=full_prompt)
        ])
        
        # Parse JSON response
        try:
            subtasks = self._parse_response(response.content)
            print(f"✅ Planner Agent: Generated {len(subtasks)} subtasks")
            return subtasks
        except Exception as e:
            print(f"❌ Planner Agent: Failed to parse response - {e}")
            print(f"Raw response: {response.content}")
            raise

    def _parse_response(self, response_text: str) -> List[Dict[str, Any]]:
        """
        Parse the LLM response into structured subtasks
        
        Args:
            response_text: Raw text response from LLM
            
        Returns:
            List of parsed subtask dictionaries
        """
        # Try to extract JSON from markdown code blocks if present
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0]
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0]
        
        # Parse JSON
        subtasks = json.loads(response_text.strip())
        
        # Validate structure
        if not isinstance(subtasks, list):
            raise ValueError("Response must be a JSON list")
        
        for task in subtasks:
            required_fields = ["id", "description", "reason", "depends_on", "legal_scope", "confidence"]
            for field in required_fields:
                if field not in task:
                    raise ValueError(f"Missing required field: {field}")
        
        return subtasks

    def save_subtasks(self, subtasks: List[Dict[str, Any]], output_path: str):
        """Save subtasks to a JSON file"""
        with open(output_path, 'w') as f:
            json.dump(subtasks, f, indent=2)
        print(f"💾 Saved subtasks to {output_path}")
