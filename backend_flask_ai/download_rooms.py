import os
import pandas as pd
import requests
from PIL import Image
from io import BytesIO

# Folder where your .parquet files are located
PARQUET_FOLDER = './'  # current folder
# Folder where all images will be saved, organized by room type
OUTPUT_FOLDER = 'rooms_dataset'

# Number of images per room category to download
MAX_IMAGES = 300

# Automatically detect URL column name
def get_url_column(df):
    for col in df.columns:
        if col.lower() in ['url', 'image_url', 'image', 'imageurl']:
            return col
    return None

# Ensure output directory exists
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Loop through all .parquet files in the folder
for parquet_file in os.listdir(PARQUET_FOLDER):
    if parquet_file.endswith('.parquet'):
        room_type = os.path.splitext(parquet_file)[0]  # e.g., 'kitchen'
        room_folder = os.path.join(OUTPUT_FOLDER, room_type)
        os.makedirs(room_folder, exist_ok=True)

        print(f"🔄 Loading {parquet_file}...")
        df = pd.read_parquet(os.path.join(PARQUET_FOLDER, parquet_file))

        url_col = get_url_column(df)
        if not url_col:
            print(f"❌ Skipping {parquet_file}: no usable URL column found.")
            continue

        urls = df[url_col].dropna().unique()[:MAX_IMAGES]
        print(f"📥 Downloading up to {len(urls)} images for: {room_type}")

        for idx, url in enumerate(urls):
            try:
                response = requests.get(url, timeout=10)
                if response.status_code == 200:
                    img = Image.open(BytesIO(response.content)).convert("RGB")
                    img_path = os.path.join(room_folder, f"{room_type}_{idx+1:03d}.jpg")
                    img.save(img_path)
            except Exception as e:
                print(f"⚠️ Failed to download image {idx+1} for {room_type}: {e}")

print("\n✅ Download complete. All room images saved to:", OUTPUT_FOLDER)
