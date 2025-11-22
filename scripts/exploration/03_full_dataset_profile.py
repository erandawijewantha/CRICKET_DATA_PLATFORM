"""
Script 4: Full Dataset Profiling
Purpose: Analyze ALL matches, not just a sample
Learning: When sampling deceives you, profile everything!
"""

import json
from pathlib import Path
from typing import Dict
from collections import Counter
import logging
from tqdm import tqdm

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FullDatasetProfiler:
    """Profile the ENTIRE dataset to find true patterns."""
    
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.json_files = sorted(list(self.data_dir.glob("*.json")))
        logger.info(f"Found {len(self.json_files)} match files")
    
    def profile_all_matches(self) -> Dict:
        """
        Profile every single match file.
        
        Real-world lesson: Sometimes you can't sample - you need the full picture.
        """
        logger.info("Profiling ALL matches (this will take a minute)...")
        
        profile = {
            "total_matches": len(self.json_files),
            "date_distribution": Counter(),
            "year_distribution": Counter(),
            "teams": Counter(),
            "match_types": Counter(),
            "venues": Counter(),
            "cities": Counter(),
            "date_range": {"min": None, "max": None},
            "missing_data": {
                "no_date": 0,
                "no_teams": 0,
                "no_venue": 0,
                "no_innings": 0
            }
        }
        
        for file_path in tqdm(self.json_files, desc="Processing matches"):
            try:
                with open(file_path, 'r') as f:
                    match_data = json.load(f)
                
                info = match_data.get("info", {})
                
                # Date analysis
                dates = info.get("dates", [])
                if dates:
                    date = dates[0]  # First date of match
                    year = date.split('-')[0]
                    
                    profile["date_distribution"][date] += 1
                    profile["year_distribution"][year] += 1
                    
                    # Track min/max
                    if profile["date_range"]["min"] is None or date < profile["date_range"]["min"]:
                        profile["date_range"]["min"] = date
                    if profile["date_range"]["max"] is None or date > profile["date_range"]["max"]:
                        profile["date_range"]["max"] = date
                else:
                    profile["missing_data"]["no_date"] += 1
                
                # Teams
                teams = info.get("teams", [])
                if teams:
                    for team in teams:
                        profile["teams"][team] += 1
                else:
                    profile["missing_data"]["no_teams"] += 1
                
                # Match type
                match_type = info.get("match_type", "unknown")
                profile["match_types"][match_type] += 1
                
                # Venue
                venue = info.get("venue", "")
                if venue:
                    profile["venues"][venue] += 1
                else:
                    profile["missing_data"]["no_venue"] += 1
                
                # City
                city = info.get("city", "")
                if city:
                    profile["cities"][city] += 1
                
                # Check innings
                innings = match_data.get("innings", [])
                if not innings:
                    profile["missing_data"]["no_innings"] += 1
                    
            except Exception as e:
                logger.warning(f"Error processing {file_path.name}: {e}")
                continue
        
        return profile
    
    def print_profile(self, profile: Dict):
        """Pretty print the full profile."""
        print("\n" + "="*80)
        print("📊 COMPLETE DATASET PROFILE")
        print("="*80)
        
        print(f"\n📈 Dataset Size:")
        print(f"   Total matches: {profile['total_matches']:,}")
        
        print(f"\n📅 Date Coverage:")
        print(f"   Earliest: {profile['date_range']['min']}")
        print(f"   Latest: {profile['date_range']['max']}")
        
        print(f"\n📆 Matches by Year:")
        for year, count in sorted(profile["year_distribution"].items()):
            bar = "█" * (count // 50)  # Simple bar chart
            print(f"   {year}: {count:4d} matches {bar}")
        
        print(f"\n🏆 Top 20 Teams by Match Count:")
        for i, (team, count) in enumerate(profile["teams"].most_common(20), 1):
            print(f"   {i:2d}. {team:30s} {count:4d} matches")
        
        print(f"\n🎯 Match Types:")
        for match_type, count in profile["match_types"].most_common():
            print(f"   - {match_type}: {count:,} matches")
        
        print(f"\n🏟️  Top 20 Venues:")
        for i, (venue, count) in enumerate(profile["venues"].most_common(20), 1):
            print(f"   {i:2d}. {venue[:50]:50s} {count:3d} matches")
        
        print(f"\n⚠️  Data Quality Issues:")
        for issue, count in profile["missing_data"].items():
            if count > 0:
                print(f"   - {issue}: {count} matches")
        
        print("="*80 + "\n")


def main():
    """Main execution."""
    logger.info("=== Full Dataset Profiling ===")
    
    data_dir = "data/raw/cricsheet/t20s_json"
    
    if not Path(data_dir).exists():
        logger.error(f"Data directory not found: {data_dir}")
        return
    
    profiler = FullDatasetProfiler(data_dir)
    profile = profiler.profile_all_matches()
    
    profiler.print_profile(profile)
    
    # Save profile
    output_path = Path("data/metadata/full_dataset_profile.json")
    with open(output_path, 'w') as f:
        # Convert Counter objects to dicts for JSON
        import json
        json_profile = {
            "total_matches": profile["total_matches"],
            "date_range": profile["date_range"],
            "year_distribution": dict(profile["year_distribution"]),
            "teams": dict(profile["teams"]),
            "match_types": dict(profile["match_types"]),
            "top_20_venues": dict(profile["venues"].most_common(20)),
            "missing_data": profile["missing_data"]
        }
        json.dump(json_profile, f, indent=2)
    
    logger.info(f"✅ Full profile saved to: {output_path}")


if __name__ == "__main__":
    main()