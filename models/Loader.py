import os
import torch
import torchvision.transforms as transforms
from PIL import Image
import torch.nn as nn

# ---- CNN Model Definition ----
class CNN(nn.Module):
    def __init__(self, num_classes):
        super(CNN, self).__init__()
        self.conv1 = nn.Conv2d(3, 32, kernel_size=3, stride=1, padding=1)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3, stride=1, padding=1)
        self.pool = nn.MaxPool2d(kernel_size=2, stride=2)
        self.fc1 = nn.Linear(64 * 32 * 32, 128)
        self.fc2 = nn.Linear(128, num_classes)
        self.relu = nn.ReLU()

    def forward(self, x):
        x = self.pool(self.relu(self.conv1(x)))
        x = self.pool(self.relu(self.conv2(x)))
        x = x.view(x.size(0), -1)
        x = self.relu(self.fc1(x))
        x = self.fc2(x)
        return x


# ---- Class labels ----
class_labels = ['Mild Impairment', 'Moderate Impairment', 'No Impairment', 'Very Mild Impairment']


# ---- Image transformation pipeline ----
transform = transforms.Compose([
    transforms.Resize((128, 128)),
    transforms.Lambda(lambda img: img.convert("RGB")),
    transforms.ToTensor(),
])

def load_model():
    """Loads and returns the trained CNN model with error handling."""
    num_classes = 4
    model_path = os.path.join(os.path.dirname(__file__), "model_V1.pth")

    if not os.path.exists(model_path):
        print(f" Model file not found at: {model_path}")
        raise FileNotFoundError(f"Model file not found at: {model_path}")

    model = CNN(num_classes)
    model.load_state_dict(torch.load(model_path, map_location=torch.device('cpu')))
    model.eval()
    
    return model

def preprocess_image(img):
    """Handles both file paths and PIL image objects."""
    if isinstance(img, str):
        # If img is a file path
        image = Image.open(img)
    elif isinstance(img, Image.Image):
        # If img is a PIL image object
        image = img
    else:
        raise ValueError("Unsupported image format. Provide a file path or PIL image object.")
    
    image = transform(image).unsqueeze(0)
    return image

def PredictImg(img):
    """Predicts the class of an MRI image."""
    try:
        model = load_model()
        image = preprocess_image(img)
        
        with torch.no_grad():
            output = model(image)
            predicted_class = output.argmax(1).item()
        
        predicted_label = class_labels[predicted_class]
        return predicted_label
    
    except FileNotFoundError as e:
        print(f"Error: {e}")
        return "Error: Model file not found."
    
    except Exception as e:
        print(f"Unexpected error: {e}")
        return "Error: Failed to predict the image."

def ConfidenceScore(img):
    """Calculates the confidence score for the MRI image classification."""
    try:
        model = load_model()
        image = preprocess_image(img)

        with torch.no_grad():
            output = model(image)
            probabilities = torch.nn.functional.softmax(output, dim=1)
            predicted_class = output.argmax(1).item()
        
        confidence = probabilities[0][predicted_class].item() * 100
        return confidence

    except FileNotFoundError as e:
        print(f"Error: {e}")
        return "Error: Model file not found."

    except Exception as e:
        print(f"Unexpected error: {e}")
        return "Error: Failed to calculate confidence score."



# img = '19.jpg'
# print(f"Class: {PredictImg(img)}, Confidence: {ConfidenceScore(img):.2f}%")