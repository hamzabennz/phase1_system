"""
Example: How to use the Phase 1 Investigation System

This demonstrates the clean, abstract usage where each component
handles its own configuration and the orchestrator just coordinates.
"""

import json
from models import GeminiModel
from planner import PlannerAgent
from search import SearchAgent
from postprocessor import PostProcessor
from filter import FilterAgent
from orchestrator import InvestigationOrchestrator


def main():
    """
    Run a complete investigation
    """
    # 1. Configure each component independently
    # Each component handles its own config/API keys/choices
    print("🔧 Configuring components...")
    
    model = GeminiModel()  # Handles its own API key from config or env
    planner = PlannerAgent(model)  # Takes whatever model you give it
    searcher = SearchAgent()  # Handles its own SERP API keys internally
    postprocessor = PostProcessor()  # Self-contained
    filter_agent = FilterAgent()  # Self-contained
    
    # 2. Create orchestrator with configured components
    orchestrator = InvestigationOrchestrator(
        planner=planner,
        searcher=searcher,
        postprocessor=postprocessor,
        filter_agent=filter_agent
    )
    
    # 3. Load case dossier
    with open("phase1_system/example_case_dossier.json", "r") as f:
        case_dossier = json.load(f)
    
    # 4. Run investigation
    results = orchestrator.run_investigation(
        case_dossier=case_dossier,
        provided_documents=None,  # Optional: paths to extra docs
        output_dir="./investigation_outputs"
    )
    
    # 5. Access results
    print("\n" + "="*60)
    print(f"✅ Investigation complete!")
    print(f"   - Generated {len(results['subtasks'])} subtasks")
    print(f"   - Found {len(results['search_results'])} search results")
    print(f"   - Processed {len(results['processed_results'])} results")
    print(f"   - Filtered to {len(results['filtered_results'])} relevant results")
    print(f"   - Approved {len(results['approved_results'])} results")
    print(f"   - Output saved to: {results['output_dir']}")
    print("="*60)


if __name__ == "__main__":
    main()
