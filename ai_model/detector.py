import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import os

class FakeNewsDetector:
    def __init__(self):
        # Using a model specifically trained for fake news detection
        self.model_name = "hamzab/roberta-fake-news-classification"
        self.tokenizer = None
        self.model = None
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
    def load_model(self):
        """Load pre-trained fake news detection model"""
        try:
            print("Loading fake news detection model...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(self.model_name)
            self.model.to(self.device)
            self.model.eval()
            print(f"✅ Model loaded successfully on {self.device}")
            print(f"✅ Using: {self.model_name}")
        except Exception as e:
            print(f"❌ Error loading model: {str(e)}")
            raise
    
    def preprocess_text(self, text, max_length=512):
        """Tokenize and prepare text for model"""
        encoding = self.tokenizer.encode_plus(
            text,
            add_special_tokens=True,
            max_length=max_length,
            padding='max_length',
            truncation=True,
            return_attention_mask=True,
            return_tensors='pt'
        )
        return encoding
    
    def predict(self, text):
        """Predict if news is fake or real"""
        if not self.model:
            self.load_model()
        
        # Preprocess
        encoding = self.preprocess_text(text)
        input_ids = encoding['input_ids'].to(self.device)
        attention_mask = encoding['attention_mask'].to(self.device)
        
        # Predict
        with torch.no_grad():
            outputs = self.model(input_ids=input_ids, attention_mask=attention_mask)
            logits = outputs.logits
            probabilities = torch.softmax(logits, dim=1)
            prediction = torch.argmax(probabilities, dim=1).item()
            confidence = probabilities[0][prediction].item()
        
        # Map prediction to label
        # This model outputs: 0 = Fake, 1 = Real
        label = "real" if prediction == 1 else "fake"
        
        return {
            'prediction': label,
            'confidence': round(confidence * 100, 2),
            'probabilities': {
                'fake': round(probabilities[0][0].item() * 100, 2),
                'real': round(probabilities[0][1].item() * 100, 2)
            }
        }

# Global detector instance
detector = FakeNewsDetector()