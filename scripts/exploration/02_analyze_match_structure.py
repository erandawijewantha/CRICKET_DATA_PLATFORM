"""
Script 3: Analyze Match Data Structure
Purpose: Understand the schema and data quality
Learning: JSON parsing, data profiling, pattern recognition
"""

import json
from pathlib import Path
from typing import Dict, List, Set
from collections import defaultdict, Counter
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MatchAnalyzer:
    """
    Analyzes cricket match JSON structure.
    
    Real-world concept: Before building pipelines, ALWAYS profile your data!
    """
    
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.json_files = list(self.data_dir.glob("*.json"))
        logger.info(f"Found {len(self.json_files)} match files")
    
    def analyze_sample(self, sample_size: int = 10) -> Dict:
        """
        Analyze a sample of matches to understand structure.
        
        Learning: Don't load all data into memory - sample first!
        """
        logger.info(f"Analyzing {sample_size} match files...")
        
        analysis = {
            "top_level_keys": Counter(),
            "match_types": Counter(),
            "teams": set(),
            "venues": set(),
            "date_range": {"min": None, "max": None},
            "innings_structure": [],
            "over_structure": [],
            "delivery_keys": Counter()
        }
        
        for i, file_path in enumerate(self.json_files[:sample_size]):
            logger.info(f"Analyzing {file_path.name}...")
            
            with open(file_path, 'r') as f:
                match_data = json.load(f)
            
            # Analyze top-level structure
            for key in match_data.keys():
                analysis["top_level_keys"][key] += 1
            
            # Extract match info
            info = match_data.get("info", {})
            
            # Match type
            match_type = info.get("match_type", "unknown")
            analysis["match_types"][match_type] += 1
            
            # Teams
            teams = info.get("teams", [])
            analysis["teams"].update(teams)
            
            # Venue
            venue = info.get("venue", "unknown")
            analysis["venues"].add(venue)
            
            # Date
            dates = info.get("dates", [])
            if dates:
                date = dates[0]
                if analysis["date_range"]["min"] is None or date < analysis["date_range"]["min"]:
                    analysis["date_range"]["min"] = date
                if analysis["date_range"]["max"] is None or date > analysis["date_range"]["max"]:
                    analysis["date_range"]["max"] = date
            
            # Analyze innings structure (first match only for brevity)
            if i == 0:
                innings = match_data.get("innings", [])
                for inning in innings:
                    # Get first over structure
                    overs = inning.get("overs", [])
                    if overs:
                        analysis["innings_structure"].append({
                            "team": inning.get("team"),
                            "over_count": len(overs)
                        })
                        
                        # Analyze first over
                        first_over = overs[0]
                        analysis["over_structure"].append({
                            "over_number": first_over.get("over"),
                            "delivery_count": len(first_over.get("deliveries", []))
                        })
                        
                        # Analyze delivery keys
                        for delivery in first_over.get("deliveries", []):
                            for key in delivery.keys():
                                analysis["delivery_keys"][key] += 1
        
        # Convert sets to lists for JSON serialization
        analysis["teams"] = sorted(list(analysis["teams"]))
        analysis["venues"] = sorted(list(analysis["venues"]))
        
        return analysis
    
    def print_analysis(self, analysis: Dict):
        """Pretty print analysis results."""
        print("\n" + "="*80)
        print("📊 CRICSHEET T20 DATA ANALYSIS")
        print("="*80)
        
        print(f"\n🏏 Dataset Overview:")
        print(f"   Total files available: {len(self.json_files)}")
        
        print(f"\n📋 Top-level Keys (found in matches):")
        for key, count in analysis["top_level_keys"].most_common():
            print(f"   - {key}: {count} matches")
        
        print(f"\n🎯 Match Types:")
        for match_type, count in analysis["match_types"].most_common():
            print(f"   - {match_type}: {count} matches")
        
        print(f"\n🏆 Teams Found (sample):")
        for i, team in enumerate(analysis["teams"][:20], 1):
            print(f"   {i:2d}. {team}")
        if len(analysis["teams"]) > 20:
            print(f"   ... and {len(analysis['teams']) - 20} more teams")
        
        print(f"\n📅 Date Range:")
        print(f"   From: {analysis['date_range']['min']}")
        print(f"   To: {analysis['date_range']['max']}")
        
        print(f"\n⚾ Innings Structure (first match):")
        for inning in analysis["innings_structure"]:
            print(f"   Team: {inning['team']}, Overs: {inning['over_count']}")
        
        print(f"\n🎾 Delivery Keys (ball-by-ball data contains):")
        for key, count in analysis["delivery_keys"].most_common():
            print(f"   - {key}: found {count} times")
        
        print("="*80 + "\n")


def main():
    """Main execution."""
    logger.info("=== Match Structure Analysis ===")
    
    # Path to extracted data
    data_dir = "data/raw/cricsheet/t20s_json"
    
    if not Path(data_dir).exists():
        logger.error(f"Data directory not found: {data_dir}")
        logger.error("Please run 01_download_cricsheet.py first!")
        return
    
    # Analyze
    analyzer = MatchAnalyzer(data_dir)
    analysis = analyzer.analyze_sample(sample_size=20)
    
    # Print results
    analyzer.print_analysis(analysis)
    
    # Save analysis
    output_path = Path("data/metadata/structure_analysis.json")
    with open(output_path, 'w') as f:
        json.dump(analysis, f, indent=2, default=str)
    
    logger.info(f"✅ Analysis saved to: {output_path}")


if __name__ == "__main__":
    main()