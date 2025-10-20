from ultralytics import YOLO

# Load a pre-trained model
model = YOLO('yolov8n.pt')

# Fine-tune the model using the correct relative path to your data
# The '../' tells it to go up one folder before looking for the dataset.
results = model.train(data='../Aadhar-card-entity-detection-1/data.yaml', epochs=50, imgsz=640)

print("Training finished! Check the 'runs' folder for your new model.")