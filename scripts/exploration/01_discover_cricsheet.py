"""
Script 1: Discover Cricsheet Data Sources
Purpose: Programmatically explore what data is available
Learning: HTTP requests, JSON parsing, file operations
"""

import requests
import json
from pathlib import Path
from typing import Dict, List
import logging

# Setup logging (always log in production!)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CricsheetDiscovery:
    """
    Discovers available datasets on Cricsheet.
    
    Real-world concept: When integrating with external data sources,
    always build a discovery layer first to understand what's available.
    """
    
    BASE_URL = "https://cricsheet.org"
    DOWNLOADS_PAGE = f"{BASE_URL}/downloads/"
    
    def __init__(self, output_dir: str = "data/metadata"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def discover_t20i_datasets(self) -> Dict:
        """
        Discover available T20I datasets.
        
        Learning point: In real projects, we don't manually check websites.
        We automate discovery so we can monitor for new data.
        """
        logger.info("Starting Cricsheet discovery...")
        
        # TODO: We'll implement web scraping here
        # For now, we'll document known endpoints
        
        datasets = {
            "t20_internationals": {
                "format": "t20",
                "type": "international",
                "url": "https://cricsheet.org/downloads/t20s.zip",
                "description": "All T20 International matches",
                "file_format": "json"
            },
            "t20_all": {
                "format": "t20",
                "type": "all",
                "url": "https://cricsheet.org/downloads/t20s_json.zip",
                "description": "All T20 matches (domestic + international)",
                "file_format": "json"
            }
        }
        
        # Save discovery results
        output_file = self.output_dir / "cricsheet_datasets.json"
        with open(output_file, 'w') as f:
            json.dump(datasets, f, indent=2)
        
        logger.info(f"Discovery complete. Results saved to {output_file}")
        return datasets
    
    def get_dataset_info(self, dataset_key: str) -> Dict:
        """Get information about a specific dataset."""
        datasets = self.discover_t20i_datasets()
        return datasets.get(dataset_key)


def main():
    """Main execution function."""
    logger.info("=== Cricsheet Data Discovery ===")
    
    discovery = CricsheetDiscovery()
    datasets = discovery.discover_t20i_datasets()
    
    # Print results
    print("\n Available Datasets:")
    print("=" * 60)
    for key, info in datasets.items():
        print(f"\n {key}")
        print(f"   Format: {info['format']}")
        print(f"   Type: {info['type']}")
        print(f"   URL: {info['url']}")
        print(f"   Description: {info['description']}")
    print("=" * 60)


if __name__ == "__main__":
    main()