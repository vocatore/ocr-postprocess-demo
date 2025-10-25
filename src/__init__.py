"""
OCR Postprocess Demo - Pacote principal

Este pacote contém módulos para processamento completo de OCR:
- image_preprocessor: Pré-processamento de imagens
- ocr_extractor: Extração de texto via Tesseract
- text_postprocessor: Pós-processamento e normalização de texto
"""

__version__ = "1.0.0"
__author__ = "OCR Demo Team"

# Importações principais
from .image_preprocessor import ImagePreprocessor
from .ocr_extractor import OCRExtractor
from .text_postprocessor import TextPostProcessor

__all__ = [
    'ImagePreprocessor',
    'OCRExtractor', 
    'TextPostProcessor'
]