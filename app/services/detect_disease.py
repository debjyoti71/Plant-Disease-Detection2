import os
import torch
import numpy as np
import pandas as pd
from PIL import Image
import torchvision.transforms.functional as TF
from .CNN import CNN, idx_to_classes
from app.core.utils import log_execution_time
import logging

logger = logging.getLogger(__name__)

# Load model and data
model_path = os.path.join("app", "models", "plant_disease_model_1_latest.pt")
disease_info_path = os.path.join("app", "data", "disease_info.csv")
supplement_info_path = os.path.join("app", "data", "supplement_info.csv")

disease_info = pd.read_csv(disease_info_path, encoding='cp1252')
supplement_info = pd.read_csv(supplement_info_path, encoding='cp1252')

model = CNN(39)
model.load_state_dict(torch.load(model_path, map_location='cpu'))
model.eval()

@log_execution_time
def predict_disease(image):
    """Predict disease from PIL image"""
    image = image.convert("RGB")
    image = image.resize((224, 224))
    input_data = TF.to_tensor(image)
    input_data = input_data.view((-1, 3, 224, 224))
    
    with torch.no_grad():
        output = model(input_data)
        output = output.detach().numpy()
        index = np.argmax(output)
        confidence = float(np.max(output))
    
    return index, confidence

def detect_disease(image):
    """Main detection function"""
    try:
        pred_index, confidence = predict_disease(image)
        
        # Get disease information
        disease_name = disease_info['disease_name'][pred_index]
        description = disease_info['description'][pred_index]
        prevention = disease_info['Possible Steps'][pred_index]
        image_url = disease_info['image_url'][pred_index]
        
        supplement_name = supplement_info['supplement name'][pred_index]
        supplement_image_url = supplement_info['supplement image'][pred_index]
        supplement_buy_link = supplement_info['buy link'][pred_index]
        
        result = {
            "disease_name": disease_name,
            "confidence": confidence,
            "description": description,
            "prevention": prevention,
            "image_url": image_url,
            "supplement": {
                "name": supplement_name,
                "image_url": supplement_image_url,
                "buy_link": supplement_buy_link
            }
        }
        
        logger.info(f"Disease detected: {disease_name} with confidence: {confidence:.2f}")
        return result
        
    except Exception as e:
        logger.error(f"Error in disease detection: {e}")
        raise