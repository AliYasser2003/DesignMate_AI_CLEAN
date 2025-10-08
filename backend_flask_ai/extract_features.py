import torch
import torchvision.models as models
import torchvision.transforms as transforms
from PIL import Image
import os
import numpy as np

DATA_DIR = 'room_dataset_custom'
OUTPUT_FILE = 'roomtype_features.npy'
LABELS_FILE = 'roomtype_labels.txt'

feature_extractor = models.resnet18(pretrained=True)
feature_extractor = torch.nn.Sequential(*(list(feature_extractor.children())[:-1]))
feature_extractor.eval()
device = torch.device("cpu")
feature_extractor.to(device)

preprocess = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

all_features = []
all_labels = []
room_names = sorted(os.listdir(DATA_DIR))

print(f"Extracting features from {len(room_names)} room types...")

for room_name in room_names:
    room_path = os.path.join(DATA_DIR, room_name)
    if not os.path.isdir(room_path):
        continue

    print(f"→ {room_name}")
    for img_name in os.listdir(room_path):
        if img_name.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
            try:
                img = Image.open(os.path.join(room_path, img_name)).convert('RGB')
                img_tensor = preprocess(img).unsqueeze(0).to(device)
                with torch.no_grad():
                    features = feature_extractor(img_tensor).squeeze().cpu().numpy()
                all_features.append(features)
                all_labels.append(room_name)
            except Exception as e:
                print(f"❌ Error in {img_name}: {e}")

all_features = np.array(all_features)
all_labels = np.array(all_labels)

np.save(OUTPUT_FILE, all_features)
np.save(LABELS_FILE.replace('.txt', '.npy'), all_labels)

with open(LABELS_FILE, 'w') as f:
    for label in sorted(set(all_labels)):
        f.write(f"{label}\n")

print(f"✅ Saved features to {OUTPUT_FILE}")
print(f"✅ Saved labels to {LABELS_FILE} and .npy file")
print(f"Total images processed: {len(all_labels)}")
