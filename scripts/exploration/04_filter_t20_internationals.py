"""
Script 4: Filter T20 Internationals from All T20s
Purpose: Separate international matches from domestic leagues
Learning: Data filtering, validation, file organization
"""

import json
from pathlib import Path
from typing import Dict, List
import logging
from tqdm import tqdm
import shutil

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class T20InternationalsFilter:
    """
    Filters T20 International matches from all T20 data.
    
    Real-world lesson: Mixed datasets are common. Always filter and validate.
    """
    
    def __init__(self, source_dir: str, output_dir: str):
        self.source_dir = Path(source_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.json_files = sorted(list(self.source_dir.glob("*.json")))
        logger.info(f"Found {len(self.json_files)} total T20 match files")
    
    def is_t20_international(self, match_data: Dict) -> bool:
        """
        Determine if a match is a T20 International.
        
        Criteria:
        - team_type must be "international" (not "club")
        - match_type must be "T20"
        - Should have proper team names (countries)
        """
        info = match_data.get("info", {})
        
        # Check team type
        team_type = info.get("team_type", "")
        if team_type != "international":
            return False
        
        # Check match type
        match_type = info.get("match_type", "")
        if match_type != "T20":
            return False
        
        # Additional validation: international teams should be countries
        teams = info.get("teams", [])
        if len(teams) != 2:
            return False
        
        # Domestic leagues often have franchise names
        # International teams are usually single words or country names
        domestic_indicators = ["riders", "kings", "super", "royals", "warriors"]
        for team in teams:
            if any(indicator in team.lower() for indicator in domestic_indicators):
                return False
        
        return True
    
    def filter_and_copy(self) -> Dict:
        """
        Filter T20Is and copy to new directory.
        
        Returns statistics about the filtering process.
        """
        logger.info("Filtering T20 International matches...")
        
        stats = {
            "total_matches": len(self.json_files),
            "t20_internationals": 0,
            "domestic_leagues": 0,
            "invalid_files": 0,
            "date_range": {"min": None, "max": None},
            "teams": set(),
            "competitions": {}
        }
        
        for file_path in tqdm(self.json_files, desc="Filtering"):
            try:
                with open(file_path, 'r') as f:
                    match_data = json.load(f)
                
                info = match_data.get("info", {})
                
                # Track competition/event
                event = info.get("event", {})
                competition = event.get("name", "unknown")
                
                if self.is_t20_international(match_data):
                    # This is a T20 International!
                    stats["t20_internationals"] += 1
                    
                    # Copy file
                    dest_path = self.output_dir / file_path.name
                    shutil.copy2(file_path, dest_path)
                    
                    # Track teams
                    teams = info.get("teams", [])
                    stats["teams"].update(teams)
                    
                    # Track date range
                    dates = info.get("dates", [])
                    if dates:
                        date = dates[0]
                        if stats["date_range"]["min"] is None or date < stats["date_range"]["min"]:
                            stats["date_range"]["min"] = date
                        if stats["date_range"]["max"] is None or date > stats["date_range"]["max"]:
                            stats["date_range"]["max"] = date
                    
                    # Track competition
                    if competition not in stats["competitions"]:
                        stats["competitions"][competition] = 0
                    stats["competitions"][competition] += 1
                else:
                    stats["domestic_leagues"] += 1
                    
            except Exception as e:
                logger.warning(f"Error processing {file_path.name}: {e}")
                stats["invalid_files"] += 1
                continue
        
        stats["teams"] = sorted(list(stats["teams"]))
        return stats
    
    def print_stats(self, stats: Dict):
        """Print filtering statistics."""
        print("\n" + "="*80)
        print("🔍 T20 INTERNATIONAL FILTERING RESULTS")
        print("="*80)
        
        print(f"\n📊 Filtering Summary:")
        print(f"   Total matches processed: {stats['total_matches']:,}")
        print(f"   ✅ T20 Internationals: {stats['t20_internationals']:,}")
        print(f"   🏟️  Domestic leagues: {stats['domestic_leagues']:,}")
        print(f"   ❌ Invalid files: {stats['invalid_files']}")
        
        print(f"\n📅 T20I Date Range:")
        print(f"   From: {stats['date_range']['min']}")
        print(f"   To: {stats['date_range']['max']}")
        
        print(f"\n🏆 T20I Teams ({len(stats['teams'])} total):")
        for i, team in enumerate(stats['teams'], 1):
            print(f"   {i:2d}. {team}")
        
        print(f"\n🎯 T20I Competitions/Series:")
        for comp, count in sorted(stats["competitions"].items(), 
                                  key=lambda x: x[1], 
                                  reverse=True)[:15]:
            print(f"   - {comp[:50]:50s} {count:3d} matches")
        
        print("="*80 + "\n")


def main():
    """Main execution."""
    logger.info("=== T20 International Filtering ===")
    
    source_dir = "data/raw/cricsheet/t20s_json"
    output_dir = "data/raw/cricsheet/t20_internationals"
    
    if not Path(source_dir).exists():
        logger.error(f"Source directory not found: {source_dir}")
        return
    
    # Filter
    filterer = T20InternationalsFilter(source_dir, output_dir)
    stats = filterer.filter_and_copy()
    
    # Print results
    filterer.print_stats(stats)
    
    # Save stats
    import json as json_module
    stats_copy = {
        "total_matches": stats["total_matches"],
        "t20_internationals": stats["t20_internationals"],
        "domestic_leagues": stats["domestic_leagues"],
        "date_range": stats["date_range"],
        "teams": stats["teams"],
        "competitions": stats["competitions"]
    }
    
    output_path = Path("data/metadata/t20i_filtering_stats.json")
    with open(output_path, 'w') as f:
        json_module.dump(stats_copy, f, indent=2)
    
    logger.info(f"✅ T20I matches saved to: {output_dir}")
    logger.info(f"✅ Statistics saved to: {output_path}")


if __name__ == "__main__":
    main()