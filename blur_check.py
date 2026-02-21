import cv2
import numpy as np
import io
from PIL import Image

def is_blurry(image_data, threshold=100.0):
    """
    Checks if an image is blurry using the Variance of Laplacian method.
    Returns True if blurry, False otherwise.
    Requires 'opencv-python' (cv2) and 'numpy'.
    """
    try:
        # Convert bytes to numpy array
        nparr = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            return True # If we can't decode, treat as "bad"
            
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        score = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # If score is below threshold, it's blurry
        return score < threshold
    except Exception as e:
        print(f"Warning: Blur check failed ({e}). Assuming not blurry.")
        return False
