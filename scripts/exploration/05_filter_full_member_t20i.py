"""
Script 5: Filter Full Member T20 Internationals
Purpose: Extract matches involving top-tier cricket nations only
Learning: Multi-criteria filtering, domain knowledge application
"""

import json
from pathlib import Path
from typing import Dict, List, Set
import logging
from tqdm import tqdm
import shutil

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FullMemberT20IFilter:
    """
    Filters T20Is to include only full member and top associate nations.
    
    Real-world lesson: Domain knowledge is critical for data filtering.
    Not all "international" matches are equal!
    """
    
    # ICC Full Members (Test playing nations) as of 2024
    FULL_MEMBERS = {
        "India", "Australia", "England", "Pakistan", "New Zealand",
        "South Africa", "West Indies", "Sri Lanka", "Bangladesh",
        "Zimbabwe", "Ireland", "Afghanistan"  # Added as full members
    }
    
    # Top Associate Members (competitive T20 teams)
    TOP_ASSOCIATES = {
        "Netherlands", "Scotland", "United Arab Emirates", 
        "Namibia", "Oman", "Papua New Guinea",
        "Nepal", "United States of America", "Canada"
    }
    
    # Combine for our target teams (Top 20)
    TARGET_TEAMS = FULL_MEMBERS | TOP_ASSOCIATES
    
    # Exclude these competition types (qualifiers and regional tournaments)
    EXCLUDE_COMPETITIONS = [
        "sub regional", "qualifier", "regional", 
        "africa region", "asia region", "europe region",
        "development", "challenge"
    ]
    
    def __init__(self, source_dir: str, output_dir: str):
        self.source_dir = Path(source_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.json_files = sorted(list(self.source_dir.glob("*.json")))
        logger.info(f"Found {len(self.json_files)} total match files")
    
    def is_mens_match(self, match_data: Dict) -> bool:
        """Check if match is men's cricket."""
        info = match_data.get("info", {})
        gender = info.get("gender", "male")  # Default to male if not specified
        return gender == "male"
    
    def is_full_member_match(self, match_data: Dict) -> bool:
        """
        Check if match involves our target teams (full members + top associates).
        
        Criteria:
        - At least one team must be from TARGET_TEAMS
        - Preferably both teams from TARGET_TEAMS
        - Excludes pure associate-only qualifiers
        """
        info = match_data.get("info", {})
        teams = info.get("teams", [])
        
        if len(teams) != 2:
            return False
        
        # Check how many target teams are involved
        target_team_count = sum(1 for team in teams if team in self.TARGET_TEAMS)
        
        # Accept if BOTH teams are target teams
        if target_team_count == 2:
            return True
        
        # Accept if ONE target team AND it's a major competition
        # (this catches cases like "India vs Hong Kong" in World Cup)
        if target_team_count == 1:
            event = info.get("event", {})
            competition = event.get("name", "").lower()
            
            # Include if it's a major tournament
            major_tournaments = [
                "world cup", "world t20", "world twenty20",
                "asia cup", "champions trophy"
            ]
            if any(tournament in competition for tournament in major_tournaments):
                return True
        
        return False
    
    def is_excluded_competition(self, match_data: Dict) -> bool:
        """Check if match is from an excluded competition type."""
        info = match_data.get("info", {})
        event = info.get("event", {})
        competition = event.get("name", "").lower()
        
        # Check if competition name contains any excluded keywords
        return any(excluded in competition for excluded in self.EXCLUDE_COMPETITIONS)
    
    def should_include_match(self, match_data: Dict) -> bool:
        """
        Master filter: determines if a match should be included.
        
        Criteria (ALL must be true):
        1. Must be men's match
        2. Must involve target teams
        3. Must NOT be excluded competition type
        """
        if not self.is_mens_match(match_data):
            return False
        
        if not self.is_full_member_match(match_data):
            return False
        
        if self.is_excluded_competition(match_data):
            return False
        
        return True
    
    def filter_and_analyze(self) -> Dict:
        """
        Filter matches and provide detailed statistics.
        """
        logger.info("Filtering for Full Member + Top Associate T20Is (Men's only)...")
        
        stats = {
            "total_processed": len(self.json_files),
            "included": 0,
            "excluded_by_gender": 0,
            "excluded_by_team": 0,
            "excluded_by_competition": 0,
            "date_range": {"min": None, "max": None},
            "teams": {},
            "competitions": {},
            "year_distribution": {}
        }
        
        for file_path in tqdm(self.json_files, desc="Filtering"):
            try:
                with open(file_path, 'r') as f:
                    match_data = json.load(f)
                
                info = match_data.get("info", {})
                
                # Track exclusion reasons
                if not self.is_mens_match(match_data):
                    stats["excluded_by_gender"] += 1
                    continue
                
                if not self.is_full_member_match(match_data):
                    stats["excluded_by_team"] += 1
                    continue
                
                if self.is_excluded_competition(match_data):
                    stats["excluded_by_competition"] += 1
                    continue
                
                # This match passed all filters!
                stats["included"] += 1
                
                # Copy file
                dest_path = self.output_dir / file_path.name
                shutil.copy2(file_path, dest_path)
                
                # Collect statistics
                teams = info.get("teams", [])
                for team in teams:
                    stats["teams"][team] = stats["teams"].get(team, 0) + 1
                
                # Date tracking
                dates = info.get("dates", [])
                if dates:
                    date = dates[0]
                    year = date.split('-')[0]
                    
                    stats["year_distribution"][year] = stats["year_distribution"].get(year, 0) + 1
                    
                    if stats["date_range"]["min"] is None or date < stats["date_range"]["min"]:
                        stats["date_range"]["min"] = date
                    if stats["date_range"]["max"] is None or date > stats["date_range"]["max"]:
                        stats["date_range"]["max"] = date
                
                # Competition tracking
                event = info.get("event", {})
                competition = event.get("name", "unknown")
                stats["competitions"][competition] = stats["competitions"].get(competition, 0) + 1
                
            except Exception as e:
                logger.warning(f"Error processing {file_path.name}: {e}")
                continue
        
        return stats
    
    def print_stats(self, stats: Dict):
        """Print comprehensive filtering statistics."""
        print("\n" + "="*80)
        print("🏏 FULL MEMBER T20 INTERNATIONALS (MEN'S) - FILTERING RESULTS")
        print("="*80)
        
        print(f"\n📊 Filtering Summary:")
        print(f"   Total matches processed: {stats['total_processed']:,}")
        print(f"   ✅ Matches included: {stats['included']:,}")
        print(f"   ❌ Excluded (women's matches): {stats['excluded_by_gender']:,}")
        print(f"   ❌ Excluded (non-target teams): {stats['excluded_by_team']:,}")
        print(f"   ❌ Excluded (qualifiers/regional): {stats['excluded_by_competition']:,}")
        
        total_excluded = (stats['excluded_by_gender'] + 
                         stats['excluded_by_team'] + 
                         stats['excluded_by_competition'])
        print(f"   📉 Total excluded: {total_excluded:,}")
        print(f"   📈 Inclusion rate: {stats['included']/stats['total_processed']*100:.1f}%")
        
        print(f"\n📅 Date Range:")
        print(f"   From: {stats['date_range']['min']}")
        print(f"   To: {stats['date_range']['max']}")
        
        years = sorted(stats["year_distribution"].items())
        print(f"\n📆 Matches by Year:")
        for year, count in years:
            bar = "█" * (count // 10)
            print(f"   {year}: {count:4d} matches {bar}")
        
        print(f"\n🏆 Teams ({len(stats['teams'])} total):")
        sorted_teams = sorted(stats["teams"].items(), key=lambda x: x[1], reverse=True)
        for i, (team, count) in enumerate(sorted_teams, 1):
            # Highlight full members vs associates
            if team in self.FULL_MEMBERS:
                marker = "⭐"
            elif team in self.TOP_ASSOCIATES:
                marker = "🌟"
            else:
                marker = "  "
            print(f"   {i:2d}. {marker} {team:30s} {count:4d} matches")
        
        print(f"\n🎯 Top 15 Competitions:")
        sorted_comps = sorted(stats["competitions"].items(), 
                            key=lambda x: x[1], 
                            reverse=True)[:15]
        for comp, count in sorted_comps:
            print(f"   - {comp[:60]:60s} {count:3d} matches")
        
        print("\n💡 Legend:")
        print("   ⭐ = ICC Full Member (Test playing nation)")
        print("   🌟 = Top Associate Member")
        
        print("="*80 + "\n")


def main():
    """Main execution."""
    logger.info("=== Full Member T20I Filtering ===")
    
    source_dir = "data/raw/cricsheet/t20s_json"
    output_dir = "data/raw/cricsheet/full_member_t20i"
    
    if not Path(source_dir).exists():
        logger.error(f"Source directory not found: {source_dir}")
        return
    
    # Filter
    filterer = FullMemberT20IFilter(source_dir, output_dir)
    stats = filterer.filter_and_analyze()
    
    # Print results
    filterer.print_stats(stats)
    
    # Save stats
    import json as json_module
    output_path = Path("data/metadata/full_member_t20i_stats.json")
    with open(output_path, 'w') as f:
        json_module.dump(stats, f, indent=2)
    
    logger.info(f"\n✅ Filtered matches saved to: {output_dir}")
    logger.info(f"✅ Statistics saved to: {output_path}")
    
    # Summary message
    print("\n" + "🎯 NEXT STEPS:")
    print("   1. Review the filtered match count - does it look reasonable?")
    print("   2. Check the team distribution - are these the teams you want?")
    print("   3. Look at competitions - bilateral series + major tournaments?")
    print("   4. If satisfied, we'll use this as our PRIMARY dataset!")
    print()


if __name__ == "__main__":
    main()