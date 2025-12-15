import pytesseract
from PIL import Image
import io
import re

# Set tesseract path for Windows
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

class ImageOCR:
    @staticmethod
    def extract_text_from_image(image_file):
        """
        Extract text from uploaded image using OCR
        
        Args:
            image_file: File object or bytes
            
        Returns:
            dict: Extracted text and metadata
        """
        try:
            # Open image
            if isinstance(image_file, bytes):
                image = Image.open(io.BytesIO(image_file))
            else:
                image = Image.open(image_file)
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Extract text using OCR
            print("🔍 Extracting text from image...")
            extracted_text = pytesseract.image_to_string(image)
            
            # Clean extracted text
            cleaned_text = ImageOCR.clean_extracted_text(extracted_text)
            
            # Get confidence score from OCR
            try:
                data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
                confidences = [int(conf) for conf in data['conf'] if int(conf) > 0]
                avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            except:
                avg_confidence = 0
            
            return {
                'text': cleaned_text,
                'raw_text': extracted_text,
                'word_count': len(cleaned_text.split()),
                'ocr_confidence': round(avg_confidence, 2),
                'success': True
            }
            
        except Exception as e:
            print(f"❌ OCR Error: {str(e)}")
            return {
                'text': '',
                'raw_text': '',
                'word_count': 0,
                'ocr_confidence': 0,
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def clean_extracted_text(text):
        """Clean and normalize OCR extracted text"""
        if not text:
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters that might be OCR errors
        text = re.sub(r'[^\w\s.,!?;:\'"()-]', '', text)
        
        # Remove very short "words" that might be noise
        words = text.split()
        words = [w for w in words if len(w) > 1 or w.lower() in ['a', 'i']]
        
        return ' '.join(words).strip()
    
    @staticmethod
    def validate_extracted_text(text, min_words=20):
        """Validate if extracted text is sufficient for analysis"""
        if not text or len(text.strip()) < 50:
            return False, "Extracted text too short"
        
        word_count = len(text.split())
        if word_count < min_words:
            return False, f"Not enough words extracted ({word_count} < {min_words})"
        
        return True, "Text valid"