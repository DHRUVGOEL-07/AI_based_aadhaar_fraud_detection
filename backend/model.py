from ultralytics import YOLO
import os

# --- Load Your Custom-Trained AI Model ---
# This line loads the 'best.pt' file you placed in the 'backend' folder.
# It uses an absolute path to ensure it's found correctly.
model_path = os.path.join(os.path.dirname(__file__), 'best.pt')
model = YOLO(model_path)

def perform_visual_check(image_path):
    """
    Performs a visual check on the uploaded image using the trained YOLOv5 model.
    Returns a dictionary with the detection status and confidence score.
    """
    try:
        # The model processes the image and looks for an Aadhaar card.
        results = model(image_path)
        
        # We check if the model detected anything.
        if results and len(results[0].boxes) > 0:
            # If something was detected, get the confidence score of the first detection.
            confidence = float(results[0].boxes.conf[0])
            return {
                "detected": True,
                "confidence": confidence
            }
        else:
            # If nothing was detected, return a negative result.
            return {
                "detected": False,
                "confidence": 0.0
            }
            
    except Exception as e:
        print(f"An error occurred during visual check: {e}")
        return {
            "detected": False,
            "confidence": 0.0,
            "error": str(e)
        }