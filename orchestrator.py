"""
Main Orchestrator - Coordinates the entire Phase 1 investigation pipeline
"""

from typing import Dict, List, Any
import json
import os

from planner import PlannerAgent
from search import SearchAgent
from postprocessor import PostProcessor
from filter import FilterAgent


class InvestigationOrchestrator:
    """
    Orchestrates the full investigation pipeline:
    Case Dossier → Planner → Search → PostProcessor → Filter → Human Review → Storage
    
    Each component is self-contained and handles its own configuration.
    """

    def __init__(
        self,
        planner: PlannerAgent,
        searcher: SearchAgent,
        postprocessor: PostProcessor,
        filter_agent: FilterAgent
    ):
        """
        Initialize the orchestrator with pre-configured components
        
        Args:
            planner: Configured PlannerAgent instance
            searcher: Configured SearchAgent instance
            postprocessor: Configured PostProcessor instance
            filter_agent: Configured FilterAgent instance
        """
        print("🚀 Initializing Investigation Orchestrator...")
        
        self.planner = planner
        self.searcher = searcher
        self.postprocessor = postprocessor
        self.filter = filter_agent
        
        print("✅ Orchestrator ready!")

    def run_investigation(
        self,
        case_dossier: Dict[str, Any],
        provided_documents: List[str] = None,
        output_dir: str = None
    ) -> Dict[str, Any]:
        """
        Run the full investigation pipeline
        
        Args:
            case_dossier: Dictionary containing case context, summary, goal, etc.
            provided_documents: List of paths to extra documents (emails, transactions, etc.)
            output_dir: Directory to save outputs
            
        Returns:
            Dictionary containing investigation results
        """
        print("\n" + "="*60)
        print("🔍 STARTING INVESTIGATION IR")
        print("="*60 + "\n")
        
        # Prepare output directory
        if output_dir is None:
            output_dir = config.OUTPUT_DIR
        os.makedirs(output_dir, exist_ok=True)
        
        # Extract case context from dossier
        case_context = self._format_case_context(case_dossier)
        
        # Step 1: Planner Agent
        print("\n📋 STEP 1: PLANNER AGENT")
        print("-" * 60)
        subtasks = self.planner.plan(case_context)
        self.planner.save_subtasks(subtasks, f"{output_dir}/subtasks.json")
        
        # Step 2: Search Agent (executes all subtasks)
        print("\n🔍 STEP 2: SEARCH AGENT")
        print("-" * 60)
        search_results = self.searcher.execute_subtasks(subtasks, provided_documents)
        self._save_json(search_results, f"{output_dir}/search_results.json")
        
        # Step 3: PostProcessor (process each subtask result independently)
        print("\n🧹 STEP 3: POSTPROCESSOR")
        print("-" * 60)
        processed_results = []
        for subtask_result in search_results:
            processed = self.postprocessor.process(subtask_result)
            processed_results.append(processed)
        self._save_json(processed_results, f"{output_dir}/processed_results.json")
        
        # Step 4: Filter Agent (filter each processed result independently)
        print("\n🔍 STEP 4: FILTER AGENT")
        print("-" * 60)
        filtered_results = []
        for processed_result in processed_results:
            filtered = self.filter.filter(processed_result, case_context)
            filtered_results.append(filtered)
        self._save_json(filtered_results, f"{output_dir}/filtered_results.json")
        
        # Step 5: Human Review (placeholder)
        print("\n👤 STEP 5: HUMAN REVIEW")
        print("-" * 60)
        approved_results = self._human_review(filtered_results)
        self._save_json(approved_results, f"{output_dir}/approved_results.json")
        
        print("\n" + "="*60)
        print("✅ INVESTIGATION IR COMPLETE")
        print("="*60 + "\n")
        
        return {
            "subtasks": subtasks,
            "search_results": search_results,
            "processed_results": processed_results,
            "filtered_results": filtered_results,
            "approved_results": approved_results,
            "output_dir": output_dir
        }

    def _format_case_context(self, case_dossier: Dict[str, Any]) -> str:
        """Format case dossier into a context string for the planner"""
        context_parts = []
        
        if "case_name" in case_dossier:
            context_parts.append(f"Case name: {case_dossier['case_name']}")
        
        if "summary" in case_dossier:
            context_parts.append(f"\nSummary:\n{case_dossier['summary']}")
        
        if "entities" in case_dossier:
            context_parts.append(f"\nEntities:\n{case_dossier['entities']}")
        
        if "investigation_goal" in case_dossier:
            context_parts.append(f"\nInvestigation Goal:\n{case_dossier['investigation_goal']}")
        
        if "relevant_law" in case_dossier:
            context_parts.append(f"\nRelevant Law:\n{case_dossier['relevant_law']}")
        
        return "\n".join(context_parts)

    def _human_review(self, filtered_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Human-in-the-loop review step
        
        TODO: Implement actual human review interface
        For now, auto-approve all results
        """
        print("👤 Human review (PLACEHOLDER - auto-approving all)")
        # PLACEHOLDER: Auto-approve for now
        return filtered_results

    def _save_json(self, data: Any, filepath: str):
        """Save data to JSON file"""
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"💾 Saved to {filepath}")


def run_investigation(
    case_dossier_path: str,
    planner: PlannerAgent,
    searcher: SearchAgent,
    postprocessor: PostProcessor,
    filter_agent: FilterAgent,
    **kwargs
) -> Dict[str, Any]:
    """
    Convenience function to run an investigation from a case dossier file
    
    Args:
        case_dossier_path: Path to JSON file containing case dossier
        planner: Configured PlannerAgent instance
        searcher: Configured SearchAgent instance
        postprocessor: Configured PostProcessor instance
        filter_agent: Configured FilterAgent instance
        **kwargs: Additional arguments for InvestigationOrchestrator.run_investigation()
        
    Returns:
        Investigation results dictionary
    """
    # Load case dossier
    with open(case_dossier_path, 'r') as f:
        case_dossier = json.load(f)
    
    # Create orchestrator and run
    orchestrator = InvestigationOrchestrator(
        planner=planner,
        searcher=searcher,
        postprocessor=postprocessor,
        filter_agent=filter_agent
    )
    return orchestrator.run_investigation(case_dossier, **kwargs)


if __name__ == "__main__":
    # Example usage
    print("Phase 1 Investigation System - Orchestrator")
    print("\nUsage:")
    print("  from models import GeminiModel")
    print("  from planner import PlannerAgent")
    print("  from search import SearchAgent")
    print("  from postprocessor import PostProcessor")
    print("  from filter import FilterAgent")
    print("  from orchestrator import run_investigation")
    print("")
    print("  # Configure components")
    print("  model = GeminiModel()")
    print("  planner = PlannerAgent(model)")
    print("  searcher = SearchAgent()")
    print("  postprocessor = PostProcessor()")
    print("  filter_agent = FilterAgent()")
    print("")
    print("  # Run investigation")
    print("  results = run_investigation(")
    print('      "path/to/case_dossier.json",')
    print("      planner=planner,")
    print("      searcher=searcher,")
    print("      postprocessor=postprocessor,")
    print("      filter_agent=filter_agent")
    print("  )")
