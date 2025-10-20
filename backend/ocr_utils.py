import cv2
import pytesseract
import re
from verhoeff import verhoeff_validate

# --- THREE different methods to prepare an image ---

def preprocess_pass_1(image_path):
    """Strategy 1: Simple Adaptive Thresholding. Good baseline."""
    try:
        img = cv2.imread(image_path)
        if img is None: return None
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        return cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
    except Exception:
        return None

def preprocess_pass_2(image_path):
    """Strategy 2: Advanced Resizing and Blurring. Good for noisy images."""
    try:
        img = cv2.imread(image_path)
        if img is None: return None
        img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        return cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2)
    except Exception:
        return None

def preprocess_pass_3(image_path):
    """Strategy 3: Simple Global Thresholding (OTSU). Good for even lighting."""
    try:
        img = cv2.imread(image_path)
        if img is None: return None
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return th
    except Exception:
        return None


# --- A single, more robust function to parse text, used by all strategies ---

def parse_text_for_details(text):
    """
    Parses a block of text to find Aadhaar details by searching the entire text
    at once, which is more robust than line-by-line parsing.
    """
    details = {"aadhaar_number": None, "name": None, "dob": None, "gender": None}
    is_valid_checksum = False

    # --- Search the entire text block for each piece of information ---

    # 1. Find Aadhaar Number
    aadhaar_pattern = r'\b\d{4}\s?\d{4}\s?\d{4}\b'
    aadhaar_match = re.search(aadhaar_pattern, text)
    if aadhaar_match:
        number_str = aadhaar_match.group(0).replace(" ", "")
        if len(number_str) == 12:
            details["aadhaar_number"] = number_str
            is_valid_checksum = verhoeff_validate(number_str)

    # 2. Find Gender
    # This pattern looks for Male/Female, case-insensitive, as a whole word.
    gender_pattern = r'\b(Male|Female)\b'
    gender_match = re.search(gender_pattern, text, re.IGNORECASE)
    if gender_match:
        details["gender"] = gender_match.group(0).capitalize()

    # 3. Find Date of Birth (This is a strong anchor point)
    dob_pattern = r'(\d{2}/\d{2}/\d{4})'
    dob_match = re.search(dob_pattern, text)
    if dob_match:
        details["dob"] = dob_match.group(0)

        # 4. Find Name (Heuristic: Use the strong DOB anchor to find the name)
        lines = text.split('\n')
        dob_line_index = -1
        for i, line in enumerate(lines):
            # Find which line number contains the DOB we just found
            if details["dob"] in line:
                dob_line_index = i
                break
        
        # If DOB was found and it's not the very first line of text...
        if dob_line_index > 0:
            potential_name_line = lines[dob_line_index - 1]
            # Clean the line: remove non-alpha chars and common OCR garbage
            cleaned_name = re.sub(r'[^a-zA-Z\s]', '', potential_name_line).strip()
            # A simple sanity check to ensure it's a plausible name
            if len(cleaned_name) > 3 and "DOB" not in cleaned_name.upper():
                details["name"] = cleaned_name
            
    return details, is_valid_checksum

# --- The main function that orchestrates the "Best of Three" strategy ---

def extract_details(image_path):
    """
    Extracts details using a merged-result strategy from three different preprocessing methods.
    """
    final_details = {"aadhaar_number": None, "name": None, "dob": None, "gender": None}
    is_valid_checksum = False
    error_message = None

    try:
        strategies = [
            ("Pass 1: Simple Adaptive", preprocess_pass_1, r'--oem 3 --psm 6'),
            ("Pass 2: Advanced", preprocess_pass_2, r'--oem 3 --psm 6'),
            ("Pass 3: Simple Global (OTSU)", preprocess_pass_3, r'--oem 3 --psm 6')
        ]
        
        for name, preprocess_func, config in strategies:
            img = preprocess_func(image_path)
            if img is not None:
                text = pytesseract.image_to_string(img, config=config)
                
                # We use our new, more robust parsing function here
                details, is_valid = parse_text_for_details(text)

                # Merge results: only add data if the slot in final_details is empty.
                for key, value in details.items():
                    if final_details.get(key) is None and value is not None:
                        final_details[key] = value
                        if key == "aadhaar_number":
                            is_valid_checksum = is_valid

        if not final_details["aadhaar_number"]:
            error_message = "Could not find a valid Aadhaar number in the image."

        return final_details, is_valid_checksum, error_message

    except pytesseract.TesseractNotFoundError:
        return {"aadhaar_number": None, "name": None, "dob": None, "gender": None}, False, "Tesseract is not installed."
    except Exception as e:
        return {"aadhaar_number": None, "name": None, "dob": None, "gender": None}, False, f"An unexpected error occurred: {e}"

