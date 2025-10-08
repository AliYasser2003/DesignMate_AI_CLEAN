from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from PIL import Image
from colorthief import ColorThief
import io, os, torch, json, joblib
import numpy as np
from torchvision import models, transforms
from sklearn.exceptions import NotFittedError

app = Flask(__name__)
CORS(app)

# Load models and labels
ROOM_TYPE_CLASSIFIER_PATH = 'roomtype_classifier_model.pkl'
ROOM_TYPE_LABELS_PATH = 'roomtype_labels.txt'
STYLE_CLASSIFIER_PATH = 'style_classifier_model.pkl'
STYLE_LABELS_PATH = 'style_labels.txt'

# Load the joblib models. Ensure these files exist in the same directory or provide full paths.
try:
    room_type_classifier = joblib.load(ROOM_TYPE_CLASSIFIER_PATH)
    style_classifier = joblib.load(STYLE_CLASSIFIER_PATH)
except FileNotFoundError as e:
    print(f"Error loading model: {e}. Make sure the .pkl files are in the correct directory.")
    # Exit or handle gracefully if models are not found
    # In a production environment, you might want to log this and return a 500 error
    exit()
except Exception as e:
    print(f"An unexpected error occurred while loading models: {e}")
    exit()

# Load labels from text files
try:
    with open(ROOM_TYPE_LABELS_PATH, 'r') as f:
        room_type_labels = sorted([line.strip() for line in f])
    with open(STYLE_LABELS_PATH, 'r') as f:
        style_labels = sorted([line.strip() for line in f])
except FileNotFoundError as e:
    print(f"Error loading labels: {e}. Make sure the .txt files are in the correct directory.")
    exit()
except Exception as e:
    print(f"An unexpected error occurred while loading labels: {e}")
    exit()

# Set device for PyTorch operations
device = torch.device("cpu") # Keep as "cpu" unless you have a GPU set up

# Initialize feature extractor
feature_extractor = models.resnet18(pretrained=True)
feature_extractor = torch.nn.Sequential(*(list(feature_extractor.children())[:-1]))
feature_extractor.eval().to(device)

# Define image transformations for feature extraction
transform_features = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

# Define your furniture recommendations data
FURNITURE_RECOMMENDATIONS_DATA ={
    "Livingroom": [
        {"name": "Accent Chair", "category": "Furniture", "image_path": "assets/images/modern_livingroom/Accent Chair.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/accent_chair.glb"},
        {"name": "Armchair", "category": "Furniture", "image_path": "assets/images/modern_livingroom/armchair.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/armchair.glb"},
        {"name": "Armoire", "category": "Furniture", "image_path": "assets/images/modern_livingroom/Armoire.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/armoire.glb"},
       
        {"name": "Bookcase", "category": "Furniture", "image_path": "assets/images/modern_livingroom/Bookcase.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/bookcase.glb"},
        {"name": "Bowl", "category": "Decor", "image_path": "assets/images/modern_livingroom/bowl.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/bowl.glb"},
        {"name": "Candles", "category": "Decor", "image_path": "assets/images/modern_livingroom/candles.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/candles.glb"},
        {"name": "Ceiling Light", "category": "Lighting", "image_path": "assets/images/modern_livingroom/Ceiling Light.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/ceiling_light.glb"},
        {"name": "Chest of Drawers", "category": "Furniture", "image_path": "assets/images/modern_livingroom/Chest of Drawers.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/chestofdrawers.glb"},
        {"name": "Desk Lamp", "category": "Lighting", "image_path": "assets/images/modern_livingroom/desklamp.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/desklamp.glb"},
        {"name": "Dining Chair (1)", "category": "Furniture", "image_path": "assets/images/modern_livingroom/diningchair(1).png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/diningchair(1).glb"},
        {"name": "Dining Chair", "category": "Furniture", "image_path": "assets/images/modern_livingroom/diningchair.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/diningchair.glb"},
        {"name": "Display Cabinet", "category": "Furniture", "image_path": "assets/images/modern_livingroom/Display Cabinet.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/display_cabinet.glb"},
        {"name": "Floor Lamp", "category": "Lighting", "image_path": "assets/images/modern_livingroom/Floor Lamp.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/floor_lamp.glb"},
        {"name": "Floor Lamp", "category": "Lighting", "image_path": "assets/images/modern_livingroom/floorlamp.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/floorlamp.glb"},
        {"name": "Frame", "category": "Decor", "image_path": "assets/images/modern_livingroom/frame.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match for frame
        {"name": "Modern Armchair", "category": "Furniture", "image_path": "assets/images/modern_livingroom/modern Armchair.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/armchair.glb"}, # Using existing armchair GLB
        {"name": "Modern Ceiling Fan", "category": "Lighting", "image_path": "assets/images/modern_livingroom/modern Ceiling fan.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/madern_fan.glb"}, # Mismatch, using madern_fan.glb
        {"name": "Modern Coffee Table", "category": "Furniture", "image_path": "assets/images/modern_livingroom/modern Coffee table.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/coffee_table.glb"},
        {"name": "Modern Floor Lamp", "category": "Lighting", "image_path": "assets/images/modern_livingroom/modern Floor lamp.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/floor_lamp.glb"}, # Using existing floor_lamp GLB
        {"name": "Modern Lamp", "category": "Lighting", "image_path": "assets/images/modern_livingroom/modern Lamp.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct match, will rely on derivation logic
        {"name": "Modern Ottoman", "category": "Furniture", "image_path": "assets/images/modern_livingroom/modern Ottoman.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/Ottoman.glb"},
        {"name": "Modern Plant", "category": "Decor", "image_path": "assets/images/modern_livingroom/modern Plant.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/plant.glb"},
        {"name": "Modern Rug", "category": "Decor", "image_path": "assets/images/modern_livingroom/modern Rug.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/modernrug.glb"},
        {"name": "Modern Side Table", "category": "Furniture", "image_path": "assets/images/modern_livingroom/modern Side table.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/side_table.glb"},
        {"name": "Modern Sofa", "category": "Furniture", "image_path": "assets/images/modern_livingroom/modern Sofa.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/modern_sofa.glb"},
        {"name": "Modern TV Stand", "category": "Furniture", "image_path": "assets/images/modern_livingroom/modern TV stand.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/modern_tv_stand.glb"},
        {"name": "Modern Wall Art", "category": "Decor", "image_path": "assets/images/modern_livingroom/modern Wall art.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/wallart.glb"},
        {"name": "Ottoman", "category": "Furniture", "image_path": "assets/images/modern_livingroom/Ottoman.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/Ottoman.glb"},
        {"name": "Pendant Light", "category": "Lighting", "image_path": "assets/images/modern_livingroom/Pendant Light.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/Pendant Light.glb"},
        {"name": "Pendant Light", "category": "Lighting", "image_path": "assets/images/modern_livingroom/pendantlight.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/pendantlight.glb"},
        {"name": "Plants", "category": "Decor", "image_path": "assets/images/modern_livingroom/Plants.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/plant.glb"}, # Using existing plant GLB
        {"name": "Plants2", "category": "Decor", "image_path": "assets/images/modern_livingroom/Plants2.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/plant.glb"}, # Using existing plant GLB
        {"name": "Pouf", "category": "Furniture", "image_path": "assets/images/modern_livingroom/Pouf.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/pouf.glb"},
        {"name": "Recliner", "category": "Furniture", "image_path": "assets/images/modern_livingroom/recliner.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/recliner.glb"},
        {"name": "Sconces", "category": "Lighting", "image_path": "assets/images/modern_livingroom/Sconces.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Sectional Sofa", "category": "Furniture", "image_path": "assets/images/modern_livingroom/Sectional Sofa.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/sectional_sofa.glb"},
        {"name": "Sofa", "category": "Furniture", "image_path": "assets/images/modern_livingroom/sofa.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match for "sofa" but there is "modern_sofa"
        {"name": "Storage Ottoman", "category": "Furniture", "image_path": "assets/images/modern_livingroom/Storage Ottoman.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/Ottoman.glb"}, # Using existing Ottoman GLB
        {"name": "Table Lamp", "category": "Lighting", "image_path": "assets/images/modern_livingroom/Table Lamp.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/table_lamp.glb"},
        {"name": "Table Lamp", "category": "Lighting", "image_path": "assets/images/modern_livingroom/tablelamp.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/table_lamp.glb"}, # Using existing table_lamp GLB
        {"name": "Vase", "category": "Decor", "image_path": "assets/images/modern_livingroom/vase.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/modern_vase.glb"}, # Using existing modern_vase GLB
        {"name": "Vanity Chair", "category": "Furniture", "image_path": "assets/images/modern_livingroom/Vanity Chair.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/vanity_chair.glb"},
        {"name": "Wall Art1", "category": "Decor", "image_path": "assets/images/modern_livingroom/Wall Art1.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Wall Art2", "category": "Decor", "image_path": "assets/images/modern_livingroom/Wall Art2.jpeg", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Wall Art3", "category": "Decor", "image_path": "assets/images/modern_livingroom/Wall Art3.jpeg", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/wallart3.glb"},
        {"name": "Wall Art4", "category": "Decor", "image_path": "assets/images/modern_livingroom/Wall Art4.jpeg", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Wall Art5 (1)", "category": "Decor", "image_path": "assets/images/modern_livingroom/Wall Art5(1).png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Wall Art5", "category": "Decor", "image_path": "assets/images/modern_livingroom/Wall Art5.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Wall Art", "category": "Decor", "image_path": "assets/images/modern_livingroom/wallart.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_livingroom/wallart.glb"},
        {"name": "Wall Sconce", "category": "Lighting", "image_path": "assets/images/modern_livingroom/wallsconce.png", "display_width": 80, "display_height": 80, "model_path": None} # No direct GLB match
    ],
    "Bedroom": [
        {"name": "Accent Chair", "category": "Furniture", "image_path": "assets/images/modern_bedroom/Accent Chair.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/accent_chair.glb"},
        {"name": "Bedframe", "category": "Furniture", "image_path": "assets/images/modern_bedroom/bedframe.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/bedframe.glb"},
        {"name": "Ceiling Light", "category": "Lighting", "image_path": "assets/images/modern_bedroom/Ceiling Light.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/ceiling_light.glb"},
        {"name": "Desk Lamp", "category": "Lighting", "image_path": "assets/images/modern_bedroom/desklamp.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/desklamp.glb"},
        {"name": "Mattress", "category": "Furniture", "image_path": "assets/images/modern_bedroom/Mattress.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Modern Curtain", "category": "Decor", "image_path": "assets/images/modern_bedroom/modern Curtain.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/moderncurtains.glb"},
        {"name": "Modern Nightstand", "category": "Furniture", "image_path": "assets/images/modern_bedroom/modern Nightstand.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/night_stand.glb"},
        {"name": "Ottoman", "category": "Furniture", "image_path": "assets/images/modern_bedroom/Ottoman.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/Ottoman.glb"},
        {"name": "Candles", "category": "Decor", "image_path": "assets/images/modern_bedroom/candles.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/candles.glb"},
        {"name": "Daybed", "category": "Furniture", "image_path": "assets/images/modern_bedroom/Daybed.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Frame", "category": "Decor", "image_path": "assets/images/modern_bedroom/frame.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Modern Bookshelf", "category": "Furniture", "image_path": "assets/images/modern_bedroom/modern Bookshelf.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/bookshelf.glb"},
        {"name": "Modern Mirror", "category": "Decor", "image_path": "assets/images/modern_bedroom/modern Mirror.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Modern Wardrobe", "category": "Furniture", "image_path": "assets/images/modern_bedroom/modern Wardrobe.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/wardrobe.glb"},
        {"name": "Armchair", "category": "Furniture", "image_path": "assets/images/modern_bedroom/armchair.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/armchair.glb"},
        {"name": "Bookcase", "category": "Furniture", "image_path": "assets/images/modern_bedroom/Bookcase.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/bookcase.glb"},
        {"name": "Chest of Drawers", "category": "Furniture", "image_path": "assets/images/modern_bedroom/Chest of Drawers.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/chestofdrawers.glb"},
        {"name": "Floor Lamp", "category": "Lighting", "image_path": "assets/images/modern_bedroom/Floor Lamp.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/floorlamp.glb"},
        {"name": "Modern Bed", "category": "Furniture", "image_path": "assets/images/modern_bedroom/modern Bed.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/modernbed.glb"},
        {"name": "Modern Dresser", "category": "Furniture", "image_path": "assets/images/modern_bedroom/modern Dresser.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/Ìdresser.glb"}, # Mismatch: `Ìdresser.glb`
        {"name": "Modern Rug", "category": "Decor", "image_path": "assets/images/modern_bedroom/modern Rug.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/modernrug.glb"},
        {"name": "Side Table", "category": "Furniture", "image_path": "assets/images/modern_bedroom/sidetable.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/sidetable.glb"},
        {"name": "Armoire", "category": "Furniture", "image_path": "assets/images/modern_bedroom/Armoire.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/armoire.glb"}, # Duplicate, using the same GLB
        {"name": "Bowl", "category": "Decor", "image_path": "assets/images/modern_bedroom/bowl.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/bowl.glb"}, # Duplicate, using the same GLB
        {"name": "Console Table", "category": "Furniture", "image_path": "assets/images/modern_bedroom/Console Table.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/console_table.glb"},
        {"name": "Floor Lamp", "category": "Lighting", "image_path": "assets/images/modern_bedroom/floorlamp.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/floorlamp.glb"}, # Duplicate, using the same GLB
        {"name": "Modern Bed 1", "category": "Furniture", "image_path": "assets/images/modern_bedroom/modern Bed1.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/modernbed1.glb"},
        {"name": "Modern Lamp (A)", "category": "Lighting", "image_path": "assets/images/modern_bedroom/modern Lamp.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/modernlamp.glb"},
        {"name": "Modern Wall Art", "category": "Decor", "image_path": "assets/images/modern_bedroom/modern Wall art.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/wallart.glb"},
        {"name": "Bar Stools", "category": "Furniture", "image_path": "assets/images/modern_bedroom/Bar Stools.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bedroom/bar_stool.glb"}
    ],
    "Kitchen": [
        {"name": "Cooktop", "category": "Furniture", "image_path": "assets/images/modern_kitchen/Cooktop.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/cooktop.glb"},
        {"name": "Countertops", "category": "Furniture", "image_path": "assets/images/modern_kitchen/Countertops.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/countertop.glb"},
        {"name": "Countertops 2", "category": "Furniture", "image_path": "assets/images/modern_kitchen/Countertops2.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/countertop.glb"}, # Using existing countertop GLB
        {"name": "Fridge", "category": "Furniture", "image_path": "assets/images/modern_kitchen/Fridge.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/fridge.glb"},
        {"name": "Kitchen Island", "category": "Furniture", "image_path": "assets/images/modern_kitchen/Kitchen Island.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/kitchen_island.glb"},
        {"name": "Modern Cabinet", "category": "Furniture", "image_path": "assets/images/modern_kitchen/modern Cabinet.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/modern_capinet.glb"},
        {"name": "Modern Clock", "category": "Decor", "image_path": "assets/images/modern_kitchen/modern Clock.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/clock.glb"},
        {"name": "Modern Dish Rack", "category": "Furniture", "image_path": "assets/images/modern_kitchen/modern Dish rack.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/dish_rack.glb"},
        {"name": "Modern Fridge", "category": "Furniture", "image_path": "assets/images/modern_kitchen/modern Fridge.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/moderfridge.glb"},
        {"name": "Modern Microwave", "category": "Furniture", "image_path": "assets/images/modern_kitchen/modern Microwave.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/microwave.glb"},
        {"name": "Modern Oven", "category": "Furniture", "image_path": "assets/images/modern_kitchen/modern Oven.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/oven.glb"},
        {"name": "Modern Stool", "category": "Furniture", "image_path": "assets/images/modern_kitchen/modern Stool.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/modern_stool.glb"},
        {"name": "Modern Trash Bin", "category": "Decor", "image_path": "assets/images/modern_kitchen/modern Trash bin.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/trash_bin.glb"},
        {"name": "Pendant Light", "category": "Lighting", "image_path": "assets/images/modern_kitchen/Pendant Light.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/pendant_light.glb"},
        {"name": "Plants", "category": "Decor", "image_path": "assets/images/modern_kitchen/Plants.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/plant.glb"},
        {"name": "Refrigerator", "category": "Furniture", "image_path": "assets/images/modern_kitchen/Refrigerator.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/fridge.glb"}, # Using existing fridge GLB
        {"name": "Spice Rack", "category": "Furniture", "image_path": "assets/images/modern_kitchen/Spice Rack.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/kitchen_rack.glb"},
        {"name": "Track Lighting (1)", "category": "Lighting", "image_path": "assets/images/modern_kitchen/Track Lighting(1).png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Upper Cabinet", "category": "Furniture", "image_path": "assets/images/modern_kitchen/Upper Cabinet.jpeg", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/topcapinet.glb"},
        {"name": "Wall Art1", "category": "Decor", "image_path": "assets/images/modern_kitchen/Wall Art1.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Wall Art3", "category": "Decor", "image_path": "assets/images/modern_kitchen/Wall Art3.jpeg", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_kitchen/wallart3.glb"},
        {"name": "Wall Art4", "category": "Decor", "image_path": "assets/images/modern_kitchen/Wall Art4.jpeg", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Wall Art5 (1)", "category": "Decor", "image_path": "assets/images/modern_kitchen/Wall Art5(1).png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Wall Art", "category": "Decor", "image_path": "assets/images/modern_kitchen/wallart.png", "display_width": 80, "display_height": 80, "model_path": None} # No direct GLB match
    ],
    "Office": [
        {"name": "Accent Chair", "category": "Furniture", "image_path": "assets/images/modern_office/Accent Chair.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/accent_chair.glb"},
        {"name": "Bowl", "category": "Decor", "image_path": "assets/images/modern_office/bowl.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/bowl.glb"},
        {"name": "Ceiling Light", "category": "Lighting", "image_path": "assets/images/modern_office/ceiling_light.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/ceiling_light.glb"},
        {"name": "Clock", "category": "Decor", "image_path": "assets/images/modern_office/clock.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/clock.glb"},
        {"name": "Desk Lamp", "category": "Lighting", "image_path": "assets/images/modern_office/desklamp.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/desklamp.glb"},
        {"name": "Floor Lamp", "category": "Lighting", "image_path": "assets/images/modern_office/Floor Lamp.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/floorlamp.glb"},
        {"name": "Floor Lamp", "category": "Lighting", "image_path": "assets/images/modern_office/floorlamp.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/floorlamp.glb"}, # Duplicate, using same GLB
        {"name": "Lamp", "category": "Lighting", "image_path": "assets/images/modern_office/lamp.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/lamp.glb"},
        {"name": "Modern Bookshelf", "category": "Furniture", "image_path": "assets/images/modern_office/modern Bookshelf.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/bookshelf.glb"},
        {"name": "Modern Clock", "category": "Decor", "image_path": "assets/images/modern_office/modern Clock.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/clock.glb"}, # Using existing clock GLB
        {"name": "Modern Desk", "category": "Furniture", "image_path": "assets/images/modern_office/modern Desk.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/desk.glb"},
        {"name": "Modern Filing Cabinet", "category": "Furniture", "image_path": "assets/images/modern_office/modern Filing cabinet.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Modern Lamp", "category": "Lighting", "image_path": "assets/images/modern_office/modern Lamp.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/modern_lamp.glb"},
        {"name": "Modern Lamp1 (1)", "category": "Lighting", "image_path": "assets/images/modern_office/modern Lamp1(1).png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/modern_lamp.glb"}, # Using existing modern_lamp GLB
        {"name": "Modern Lamp1", "category": "Lighting", "image_path": "assets/images/modern_office/modern Lamp1.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/modern_lamp.glb"}, # Using existing modern_lamp GLB
        {"name": "Modern Office Chair", "category": "Furniture", "image_path": "assets/images/modern_office/modern Office chair.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/modern_chair.glb"},
        {"name": "Modern Plant", "category": "Decor", "image_path": "assets/images/modern_office/modern Plant.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/plant.glb"},
        {"name": "Modern Printer Stand", "category": "Furniture", "image_path": "assets/images/modern_office/modern Printer stand.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/printer.glb"},
        {"name": "Modern Rug", "category": "Decor", "image_path": "assets/images/modern_office/modern Rug.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/rug.glb"},
        {"name": "Modern Trash Bin", "category": "Decor", "image_path": "assets/images/modern_office/modern Trash bin.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/trash_bin.glb"},
        {"name": "Modern Wall Art", "category": "Decor", "image_path": "assets/images/modern_office/modern Wall art.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/wallart.glb"},
        {"name": "Modern Wall Shelf", "category": "Furniture", "image_path": "assets/images/modern_office/modern Wall shelf.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/wallshelf.glb"},
        {"name": "Modern Whiteboard", "category": "Furniture", "image_path": "assets/images/modern_office/modern Whiteboard.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/blackboard.glb"}, # Mismatch: blackboard.glb
        {"name": "Plants", "category": "Decor", "image_path": "assets/images/modern_office/Plants.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/plant.glb"}, # Duplicate, using same GLB
        {"name": "Pouf", "category": "Furniture", "image_path": "assets/images/modern_office/Pouf.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/pouf.glb"},
        {"name": "Recessed Lighting", "category": "Lighting", "image_path": "assets/images/modern_office/Recessed Lighting.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/celling_lamp.glb"}, # Mismatch: celling_lamp.glb
        {"name": "Rug", "category": "Decor", "image_path": "assets/images/modern_office/rug.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/rug.glb"}, # Duplicate, using same GLB
        {"name": "Track Lighting (1)", "category": "Lighting", "image_path": "assets/images/modern_office/Track Lighting(1).png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Vanity Chair", "category": "Furniture", "image_path": "assets/images/modern_office/Vanity Chair.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/vanity_chair.glb"},
        {"name": "Wall Art1", "category": "Decor", "image_path": "assets/images/modern_office/Wall Art1.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Wall Art3", "category": "Decor", "image_path": "assets/images/modern_office/Wall Art3.jpeg", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/wallart3.glb"},
        {"name": "Wall Art4", "category": "Decor", "image_path": "assets/images/modern_office/Wall Art4.jpeg", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Wall Art5 (1)", "category": "Decor", "image_path": "assets/images/modern_office/Wall Art5(1).png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Wall Art5", "category": "Decor", "image_path": "assets/images/modern_office/Wall Art5.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Wall Art", "category": "Decor", "image_path": "assets/images/modern_office/wallart.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_office/wallart.glb"}, # Duplicate, using same GLB
        {"name": "Wall Sconce", "category": "Lighting", "image_path": "assets/images/modern_office/wallsconce.png", "display_width": 80, "display_height": 80, "model_path": None} # No direct GLB match
    ],
    "Bathroom": [
        {"name": "Bathroom Faucet", "category": "Furniture", "image_path": "assets/images/modern_bath/Bathroom Faucet.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bath/bathroom_faucet.glb"},
        {"name": "Bathroom Faucet1", "category": "Furniture", "image_path": "assets/images/modern_bath/Bathroom Faucet1.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bath/bathroom_faucet1.glb"},
        {"name": "Bathroom Mirror", "category": "Decor", "image_path": "assets/images/modern_bath/Bathroom Mirror.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bath/bathroom_mirror.glb"},
        {"name": "Bathtub 1", "category": "Furniture", "image_path": "assets/images/modern_bath/Bathtub 1.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Bathtub", "category": "Furniture", "image_path": "assets/images/modern_bath/Bathtub.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Modern Rug", "category": "Decor", "image_path": "assets/images/modern_bath/moder Rug.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bath/modern_rug.glb"},
        {"name": "Modern Bathtub", "category": "Furniture", "image_path": "assets/images/modern_bath/modern Bathtub.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Modern Bathtub1", "category": "Furniture", "image_path": "assets/images/modern_bath/modern Bathtub1.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Modern Cabinet", "category": "Furniture", "image_path": "assets/images/modern_bath/modern Cabinet.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Modern Laundry Hamper", "category": "Furniture", "image_path": "assets/images/modern_bath/modern Laundry hamper.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Modern Mirror", "category": "Decor", "image_path": "assets/images/modern_bath/modern Mirror.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bath/modern_mirror.glb"},
        {"name": "Modern Shower Curtain", "category": "Decor", "image_path": "assets/images/modern_bath/modern Shower curtain.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bath/modern_shower_curtain.glb"},
        {"name": "Modern Vanity", "category": "Furniture", "image_path": "assets/images/modern_bath/modern Vanity.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Modern Vanity1", "category": "Furniture", "image_path": "assets/images/modern_bath/modern Vanity1.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bath/modern_vanity1.glb"},
        {"name": "Recessed Lighting", "category": "Lighting", "image_path": "assets/images/modern_bath/Recessed Lighting.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bath/recessed_lighting.glb"},
        {"name": "Shower Curtain", "category": "Decor", "image_path": "assets/images/modern_bath/Shower Curtain.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bath/shower_curtain.glb"},
        {"name": "Shower Head", "category": "Furniture", "image_path": "assets/images/modern_bath/Shower Head.png", "display_width": 80, "display_height": 80, "model_path": None}, # No direct GLB match
        {"name": "Toilet", "category": "Furniture", "image_path": "assets/images/modern_bath/Toilet.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bath/toilet.glb"},
        {"name": "Towel Rack", "category": "Furniture", "image_path": "assets/images/modern_bath/Towel Rack.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bath/towel_rack.glb"},
        {"name": "Vanity Cabinet", "category": "Furniture", "image_path": "assets/images/modern_bath/Vanity Cabinet.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_bath/vanity_cabinet.glb"}
    ],
    "Diningroom": [
        {"name": "Modern Buffet Table", "category": "Furniture", "image_path": "assets/images/modern_diningroom/modern Buffet table.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_diningroom/buffet.glb"},
        {"name": "Modern Dining Chair", "category": "Furniture", "image_path": "assets/images/modern_diningroom/modern Dining chair.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_diningroom/dining_chair.glb"},
        {"name": "Modern Dining Chair1", "category": "Furniture", "image_path": "assets/images/modern_diningroom/modern Dining chair1.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_diningroom/diningchair1.glb"},
        {"name": "Modern Dining Table", "category": "Furniture", "image_path": "assets/images/modern_diningroom/modern Dining table.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_diningroom/diningtable.glb"},
        {"name": "Modern Rug", "category": "Decor", "image_path": "assets/images/modern_diningroom/modern Rug.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_diningroom/rug.glb"},
        {"name": "Modern Vase", "category": "Decor", "image_path": "assets/images/modern_diningroom/modern Vase.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_diningroom/modern_vase.glb"},
        {"name": "Modern Vase1", "category": "Decor", "image_path": "assets/images/modern_diningroom/modern Vase1.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_diningroom/modern_vase1.glb"},
        {"name": "Modern Wall Shelf", "category": "Furniture", "image_path": "assets/images/modern_diningroom/modern Wall shelf.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_diningroom/wall_shelf_unit.glb"}
    ],
    "Classroom": [
        {"name": "Modern Bookshelf", "category": "Furniture", "image_path": "assets/images/modern_classroom/modern Bookshelf.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_classroom/bookshelf.glb"},
        {"name": "Modern Chair", "category": "Furniture", "image_path": "assets/images/modern_classroom/modern Chair.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_classroom/modern_chair.glb"},
        {"name": "Modern Chalkboard", "category": "Furniture", "image_path": "assets/images/modern_classroom/modern Chalkboard.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_classroom/blackboard.glb"},
        {"name": "Modern Clock", "category": "Decor", "image_path": "assets/images/modern_classroom/modern Clock.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_classroom/clock.glb"},
        {"name": "Modern Plant", "category": "Decor", "image_path": "assets/images/modern_classroom/modern Plant.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_classroom/plant.glb"},
        {"name": "Modern Projector", "category": "Furniture", "image_path": "assets/images/modern_classroom/modern Projector.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_classroom/projector.glb"},
        {"name": "Modern Student Desk", "category": "Furniture", "image_path": "assets/images/modern_classroom/modern Student desk.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_classroom/desk.glb"},
        {"name": "Modern Teacher Desk", "category": "Furniture", "image_path": "assets/images/modern_classroom/modern Teacher desk.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_classroom/teacher_desk.glb"},
        {"name": "Modern Whiteboard", "category": "Furniture", "image_path": "assets/images/modern_classroom/modern Whiteboard.png", "display_width": 80, "display_height": 80, "model_path": "assets/models/model_classroom/blackboard.glb"}
    ]
}

@app.route('/recommend', methods=['POST'])
def recommend():
    f = request.files.get('image')
    if not f:
        return jsonify({'error': 'No image uploaded'}), 400

    try:
        img_bytes = f.read()
        # Get a palette of dominant colors (e.g., up to 4 colors)
        color_thief = ColorThief(io.BytesIO(img_bytes))
        dominant_colors_rgb = color_thief.get_palette(color_count=4)
        hex_colors = ['#{:02x}{:02x}{:02x}'.format(r, g, b) for r, g, b in dominant_colors_rgb]

        img_pil = Image.open(io.BytesIO(img_bytes)).convert('RGB')
        img_tensor = transform_features(img_pil).unsqueeze(0).to(device)

        with torch.no_grad():
            features = feature_extractor(img_tensor).squeeze().cpu().numpy().reshape(1, -1)

        room_type_proba = room_type_classifier.predict_proba(features)[0]
        style_proba = style_classifier.predict_proba(features)[0]

        room_type_confidence = np.max(room_type_proba)
        style_confidence = np.max(style_proba)

        room_type_index = np.argmax(room_type_proba)
        style_index = np.argmax(style_proba)

        CONFIDENCE_THRESHOLD = 0.5
        if room_type_confidence < CONFIDENCE_THRESHOLD or style_confidence < CONFIDENCE_THRESHOLD:
            return jsonify({"error": "Unable to recognize the content of the image. Please try another image."}), 200

        room_type = room_type_labels[room_type_index].strip().title()
        room_style = style_labels[style_index].strip().title()

        fallback_room_type = "Livingroom"
        selected_type = room_type if room_type in FURNITURE_RECOMMENDATIONS_DATA else fallback_room_type
        furniture_data = FURNITURE_RECOMMENDATIONS_DATA.get(selected_type, [])

        recommendations = []
        for item in furniture_data:
            image_path = item["image_path"]
            # Prioritize model_path if provided, otherwise derive from image_path
            model_path = item.get("model_path")
            if model_path is None:
                # Assuming model_path can be derived by changing 'images' to 'models' and .png/.jpg/.jpeg to .glb
                # This is a common convention but might need adjustment based on your actual file structure
                model_path_derived = image_path.replace("assets/images/", "assets/models/").split('.')[0] + ".glb"
                # Check if the derived .glb model path exists
                if os.path.exists(os.path.join(app.root_path, model_path_derived)):
                    model_path = model_path_derived
                else:
                    model_path = None # If GLB doesn't exist, set to None


            recommendations.append({
                "name": item["name"],
                "category": item["category"],
                "image_path": image_path,
                "display_width": item["display_width"],
                "display_height": item["display_height"],
                "model_path": model_path, # Use the determined model_path
                "price": 199.99,
                "availability": "In stock"
            })

        return jsonify({
            "detectedRoomType": room_type,
            "roomStyle": room_style,
            "dominantColorHexes": hex_colors, # Changed to send a list of hex colors
            "furnitureRecommendations": recommendations
        })

    except NotFittedError:
        return jsonify({"error": "Model not fitted properly. Please retrain."}), 500
    except Exception as e:
        app.logger.error(f"An error occurred in /recommend: {e}", exc_info=True)
        return jsonify({"error": "Internal server error", "details": str(e)}), 500

@app.route('/ai-layouts', methods=['POST'])
def get_ai_layouts():
    data = request.get_json()
    room_type = data.get("roomType", "").strip().title()
    style = data.get("roomStyle", "").strip().title()
    folder_path = f"static/layouts/{room_type}/{style}"
    try:
        # Check if the directory exists to prevent FileNotFoundError
        if not os.path.isdir(folder_path):
            return jsonify({"images": []}), 200 # Return empty list if the folder does not exist

        images = sorted(os.listdir(folder_path))[:10]
        image_urls = [f"/static/layouts/{room_type}/{style}/{img}" for img in images]
        return jsonify({"images": image_urls}), 200
    except Exception as e:
        app.logger.error(f"An error occurred in /ai-layouts: {e}", exc_info=True)
        return jsonify({"error": str(e)}), 500

@app.route('/static/layouts/<room_type>/<style>/<filename>')
def serve_layout_image(room_type, style, filename):
    # This route serves static layout images from the specified folder
    # Ensure the base directory 'static/layouts' is correctly managed relative to your app.py
    base_dir = os.path.join(app.root_path, 'static', 'layouts', room_type, style)
    return send_from_directory(base_dir, filename)

@app.route('/assets/models/<path:filename>')
def serve_model(filename):
    # This route serves 3D models from the 'assets/models' directory
    # Adjust this path based on where your .glb files are stored
    return send_from_directory(os.path.join(app.root_path, 'assets', 'models'), filename)


if __name__ == '__main__':
    import os
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
