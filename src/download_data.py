"""
Script to download the DAiSEE dataset using Kaggle API
Requires: kaggle.json credentials file in ~/.kaggle/
"""

import os
import sys
import zipfile
import requests
from pathlib import Path
from tqdm import tqdm

# Add parent directory to path to import config
sys.path.append(str(Path(__file__).parent.parent))
import config


class DAiSEEDownloader:
    """Download and extract DAiSEE dataset"""
    
    def __init__(self):
        self.raw_data_dir = config.RAW_DATA_DIR
        self.kaggle_dataset = config.KAGGLE_DATASET
        
    def check_kaggle_credentials(self):
        """Check if Kaggle credentials are available"""
        kaggle_dir = Path.home() / '.kaggle'
        kaggle_json = kaggle_dir / 'kaggle.json'
        
        if not kaggle_json.exists():
            print("X Kaggle credentials not found!")
            print("Please follow these steps:")
            print("1. Go to https://www.kaggle.com/account")
            print("2. Click 'Create New API Token'")
            print("3. Save kaggle.json to ~/.kaggle/ (or C:\\Users\\<User>\\.kaggle\\ on Windows)")
            print("4. Set permissions: chmod 600 ~/.kaggle/kaggle.json")
            return False
        
        print("+ Kaggle credentials found")
        return True
    
    def download_via_kaggle_api(self):
        """Download dataset using Kaggle API"""
        print(f"\n>> Downloading {self.kaggle_dataset} from Kaggle...")
        
        try:
            from kaggle.api.kaggle_api_extended import KaggleApi
            
            # Initialize API
            api = KaggleApi()
            api.authenticate()
            
            # Download dataset
            api.dataset_download_files(
                self.kaggle_dataset,
                path=self.raw_data_dir,
                unzip=True
            )
            
            print("+ Download completed successfully!")
            return True
            
        except ImportError:
            print("X Kaggle API not installed. Install with: pip install kaggle")
            return False
        except Exception as e:
            print(f"X Error downloading dataset: {e}")
            return False
    
    def download_via_direct_link(self, url):
        """
        Alternative: Download from direct link if available
        This is a placeholder - update with actual DAiSEE download URL if available
        """
        print(f"\n>> Downloading from direct link...")
        
        try:
            response = requests.get(url, stream=True)
            total_size = int(response.headers.get('content-length', 0))
            
            zip_path = os.path.join(self.raw_data_dir, 'daisee.zip')
            
            with open(zip_path, 'wb') as file, tqdm(
                desc="Downloading",
                total=total_size,
                unit='iB',
                unit_scale=True,
                unit_divisor=1024,
            ) as pbar:
                for data in response.iter_content(chunk_size=1024):
                    size = file.write(data)
                    pbar.update(size)
            
            print("+ Download completed!")
            
            # Extract
            print(">> Extracting files...")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(self.raw_data_dir)
            
            print("+ Extraction completed!")
            os.remove(zip_path)
            
            return True
            
        except Exception as e:
            print(f"X Error: {e}")
            return False
    
    def verify_dataset(self):
        """Verify that dataset was downloaded correctly"""
        print("\n>> Verifying dataset...")
        
        # Check for expected directories/files
        expected_dirs = ['Train', 'Validation', 'Test']
        found = []
        
        for root, dirs, files in os.walk(self.raw_data_dir):
            for dir_name in expected_dirs:
                if dir_name in dirs:
                    found.append(dir_name)
        
        if len(found) >= 2:
            print(f"+ Dataset verification passed! Found: {', '.join(found)}")
            return True
        else:
            print(f"! Warning: Expected directories not found. Found: {', '.join(found) if found else 'None'}")
            print(f"Please check {self.raw_data_dir}")
            return False
    
    def run(self, use_kaggle=True, direct_url=None):
        """Main download process"""
        print("=" * 60)
        print("DAiSEE Dataset Downloader")
        print("=" * 60)
        
        # Create directory
        os.makedirs(self.raw_data_dir, exist_ok=True)
        
        if use_kaggle:
            if not self.check_kaggle_credentials():
                print("\n* Alternative: Provide a direct download URL")
                return False
            
            success = self.download_via_kaggle_api()
        elif direct_url:
            success = self.download_via_direct_link(direct_url)
        else:
            print("X No download method specified!")
            return False
        
        if success:
            self.verify_dataset()
        
        return success


def main():
    """Main function"""
    downloader = DAiSEEDownloader()
    
    # Try Kaggle API first
    success = downloader.run(use_kaggle=True)
    
    # If Kaggle fails, you can provide a direct URL
    # success = downloader.run(use_kaggle=False, direct_url='YOUR_DIRECT_URL_HERE')
    
    if success:
        print("\n+ Dataset is ready for preprocessing!")
    else:
        print("\nX Dataset download failed. Please download manually.")
        print(f"Place the dataset in: {config.RAW_DATA_DIR}")


if __name__ == '__main__':
    main()
