import os

folder = './'  # Use full path if not in current directory
new_names = []

for i, filename in enumerate(sorted(os.listdir(folder))):
    if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
        ext = os.path.splitext(filename)[1]
        new_name = f'product_{i + 1}{ext}'
        new_names.append(new_name)
        os.rename(os.path.join(folder, filename), os.path.join(folder, new_name))

print("✅ Renamed all images successfully!")
