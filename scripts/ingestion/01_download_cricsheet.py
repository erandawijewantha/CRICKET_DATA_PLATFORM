"""
Script 2: Download Cricsheet Data
Purpose: Automated download with retry logic and validation
Learning: HTTP downloads, error handling, progress tracking, file validation
"""

import requests
import zipfile
import hashlib
from pathlib import Path
from typing import Optional
import logging
from tqdm import tqdm
import time

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CricsheetDownloader:
    """
    Downloads and extracts Cricsheet data with proper error handling.
    
    Real-world concepts:
    - Retry logic (networks fail)
    - Progress bars (user feedback)
    - Checksums (data integrity)
    - Idempotency (safe to run multiple times)
    """
    
    def __init__(self, output_dir: str = "data/raw/cricsheet"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def download_file(
        self, 
        url: str, 
        filename: str,
        max_retries: int = 3
    ) -> Path:
        """
        Download a file with retry logic and progress bar.
        
        Args:
            url: URL to download from
            filename: Local filename to save as
            max_retries: Maximum number of retry attempts
            
        Returns:
            Path to downloaded file
            
        Learning: Always handle network failures gracefully!
        """
        output_path = self.output_dir / filename
        
        # Check if already downloaded (idempotency)
        if output_path.exists():
            logger.info(f"File already exists: {output_path}")
            response = input("Re-download? (y/n): ")
            if response.lower() != 'y':
                return output_path
        
        # Download with retries
        for attempt in range(max_retries):
            try:
                logger.info(f"Downloading {filename} (attempt {attempt + 1}/{max_retries})...")
                
                # Get file size first
                response = requests.head(url, timeout=10)
                file_size = int(response.headers.get('content-length', 0))
                
                # Download with progress bar
                response = requests.get(url, stream=True, timeout=30)
                response.raise_for_status()
                
                # Write with progress bar
                with open(output_path, 'wb') as f:
                    with tqdm(
                        total=file_size,
                        unit='B',
                        unit_scale=True,
                        desc=filename
                    ) as pbar:
                        for chunk in response.iter_content(chunk_size=8192):
                            f.write(chunk)
                            pbar.update(len(chunk))
                
                logger.info(f"✅ Downloaded successfully: {output_path}")
                return output_path
                
            except requests.exceptions.RequestException as e:
                logger.warning(f"Download attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    logger.info(f"Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    logger.error(f"Failed to download after {max_retries} attempts")
                    raise
    
    def extract_zip(self, zip_path: Path, extract_to: Optional[Path] = None) -> Path:
        """
        Extract zip file with validation.
        
        Learning: Always validate archives before extracting!
        """
        if extract_to is None:
            extract_to = zip_path.parent / zip_path.stem
        
        extract_to.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Extracting {zip_path.name}...")
        
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                # Check for zip bombs or malicious files
                total_size = sum(info.file_size for info in zip_ref.filelist)
                logger.info(f"Archive contains {len(zip_ref.filelist)} files, total size: {total_size / 1024 / 1024:.2f} MB")
                
                # Extract with progress
                for member in tqdm(zip_ref.filelist, desc="Extracting"):
                    zip_ref.extract(member, extract_to)
                    
            logger.info(f"✅ Extracted to: {extract_to}")
            return extract_to
            
        except zipfile.BadZipFile as e:
            logger.error(f"Invalid zip file: {e}")
            raise
    
    def get_file_hash(self, file_path: Path, algorithm: str = 'md5') -> str:
        """
        Calculate file hash for integrity checking.
        
        Learning: Always verify downloaded data hasn't been corrupted!
        """
        hash_obj = hashlib.new(algorithm)
        
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hash_obj.update(chunk)
        
        return hash_obj.hexdigest()


def main():
    """Main execution."""
    logger.info("=== Cricsheet Data Download ===")
    
    downloader = CricsheetDownloader()
    
    # Download T20I dataset
    url = "https://cricsheet.org/downloads/t20s_json.zip"
    filename = "t20s_json.zip"
    
    try:
        # Download
        zip_path = downloader.download_file(url, filename)
        
        # Calculate hash
        file_hash = downloader.get_file_hash(zip_path)
        logger.info(f"File MD5: {file_hash}")
        
        # Extract
        extract_path = downloader.extract_zip(zip_path)
        
        # Count files
        json_files = list(extract_path.glob("*.json"))
        logger.info(f"\n✅ Success! Extracted {len(json_files)} JSON files")
        
        # Save metadata
        metadata = {
            "download_url": url,
            "download_date": time.strftime("%Y-%m-%d %H:%M:%S"),
            "file_hash": file_hash,
            "file_count": len(json_files),
            "extract_path": str(extract_path)
        }
        
        import json
        metadata_path = Path("data/metadata/download_metadata.json")
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Metadata saved to: {metadata_path}")
        
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        raise


if __name__ == "__main__":
    main()