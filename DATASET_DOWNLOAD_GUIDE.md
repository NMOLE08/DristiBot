# DAiSEE Dataset Download Guide

## Issue: Kaggle Download Failed (403 Forbidden)

The Kaggle dataset link is either:
- Not publicly available
- Requires special permissions
- May be outdated

## ✅ Official DAiSEE Dataset Source

**Official Website:**  
https://people.iith.ac.in/vineethnb/resources/daisee/index.html

**Maintained by:** IIT Hyderabad (Dataset Creators)

**Dataset Size:** ~15 GB

**Dataset Details:**
- 9,068 video snippets
- 112 unique users
- 4 affective states: Boredom, Confusion, Engagement, Frustration
- Each state labeled across 4 levels: Very Low, Low, High, Very High
- Split into Train, Validation, and Test sets

## Download Instructions

### Option 1: Manual Download from Official Source (Recommended)

1. **Visit the official page:**
   ```
   https://people.iith.ac.in/vineethnb/resources/daisee/index.html
   ```

2. **Request Access:**
   - Fill out the download form on the website
   - You may need to provide:
     - Your name and email
     - Institution/affiliation
     - Purpose of use (research/academic)

3. **Download the Dataset:**
   - Once approved, download the dataset files (~15 GB)
   - Extract to: `E:\emotions\data\raw\`

4. **Verify Structure:**
   Your directory should look like:
   ```
   E:\emotions\data\raw\
   ├── Train\
   ├── Validation\
   └── Test\
   ```

### Option 2: Alternative Platforms

#### A. Deep Lake (ActiveLoop)
```python
# Install deeplake
pip install deeplake

# Load dataset
import deeplake
ds = deeplake.load("hub://activeloop/daisee")
```

#### B. Hugging Face
Check: https://huggingface.co/datasets (search for "DAiSEE")

## Next Steps After Download

Once you have the dataset in `E:\emotions\data\raw\`:

1. **Verify the structure:**
   ```bash
   python -c "import os; print(os.listdir('data/raw'))"
   ```

2. **Start preprocessing:**
   ```bash
   python src/data_loader.py
   ```
   This will take several hours to process 9,000+ videos.

## Test with Sample Data (Optional)

If you want to test the system before downloading 15GB:

1. Create a small test dataset with a few videos
2. Place them in `data/raw/Train/` with the same structure
3. Run preprocessing on the sample
4. Test the training pipeline

Let me know which approach you'd like to take!
