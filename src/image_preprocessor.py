"""
Módulo para pré-processamento de imagens para melhorar a qualidade do OCR.
Inclui funções para redimensionamento, filtros, binarização e correção de rotação.
"""

import cv2
import numpy as np
from PIL import Image, ImageEnhance
from skimage import morphology
from typing import Tuple, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ImagePreprocessor:
    """Classe para pré-processamento de imagens para OCR."""
    
    def __init__(self):
        self.original_image = None
        self.processed_image = None
    
    def load_image(self, image_path: str) -> np.ndarray:
        """
        Carrega uma imagem do disco.
        
        Args:
            image_path: Caminho para a imagem
            
        Returns:
            Imagem carregada como array numpy
        """
        try:
            self.original_image = cv2.imread(image_path)
            if self.original_image is None:
                raise ValueError(f"Não foi possível carregar a imagem: {image_path}")
            
            logger.info(f"Imagem carregada: {image_path}, Dimensões: {self.original_image.shape}")
            return self.original_image
        except Exception as e:
            logger.error(f"Erro ao carregar imagem: {e}")
            raise
    
    def resize_image(self, image: np.ndarray, target_height: int = 800) -> np.ndarray:
        """
        Redimensiona a imagem mantendo a proporção.
        
        Args:
            image: Imagem de entrada
            target_height: Altura alvo em pixels
            
        Returns:
            Imagem redimensionada
        """
        height, width = image.shape[:2]
        
        if height <= target_height:
            return image
        
        # Calcula nova largura mantendo proporção
        ratio = target_height / height
        new_width = int(width * ratio)
        
        resized = cv2.resize(image, (new_width, target_height), interpolation=cv2.INTER_AREA)
        logger.info(f"Imagem redimensionada de {width}x{height} para {new_width}x{target_height}")
        
        return resized
    
    def convert_to_grayscale(self, image: np.ndarray) -> np.ndarray:
        """
        Converte imagem para escala de cinza.
        
        Args:
            image: Imagem colorida
            
        Returns:
            Imagem em escala de cinza
        """
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            logger.info("Imagem convertida para escala de cinza")
            return gray
        return image
    
    def enhance_contrast(self, image: np.ndarray, factor: float = 1.5) -> np.ndarray:
        """
        Melhora o contraste da imagem.
        
        Args:
            image: Imagem de entrada
            factor: Fator de melhoria do contraste (1.0 = sem mudança)
            
        Returns:
            Imagem com contraste melhorado
        """
        # Converte para PIL para usar ImageEnhance
        pil_image = Image.fromarray(image)
        enhancer = ImageEnhance.Contrast(pil_image)
        enhanced = enhancer.enhance(factor)
        
        result = np.array(enhanced)
        logger.info(f"Contraste melhorado com fator {factor}")
        
        return result
    
    def remove_noise(self, image: np.ndarray, kernel_size: int = 3) -> np.ndarray:
        """
        Remove ruído da imagem usando filtro mediano.
        
        Args:
            image: Imagem de entrada
            kernel_size: Tamanho do kernel do filtro
            
        Returns:
            Imagem com ruído reduzido
        """
        denoised = cv2.medianBlur(image, kernel_size)
        logger.info(f"Ruído removido com kernel de tamanho {kernel_size}")
        
        return denoised
    
    def apply_gaussian_blur(self, image: np.ndarray, kernel_size: int = 5, sigma: float = 1.0) -> np.ndarray:
        """
        Aplica desfoque gaussiano suave.
        
        Args:
            image: Imagem de entrada
            kernel_size: Tamanho do kernel (deve ser ímpar)
            sigma: Desvio padrão
            
        Returns:
            Imagem com desfoque aplicado
        """
        if kernel_size % 2 == 0:
            kernel_size += 1
        
        blurred = cv2.GaussianBlur(image, (kernel_size, kernel_size), sigma)
        logger.info(f"Desfoque gaussiano aplicado (kernel: {kernel_size}, sigma: {sigma})")
        
        return blurred
    
    def binarize_image(self, image: np.ndarray, method: str = 'otsu') -> np.ndarray:
        """
        Binariza a imagem (preto e branco).
        
        Args:
            image: Imagem em escala de cinza
            method: Método de binarização ('otsu', 'adaptive', 'threshold')
            
        Returns:
            Imagem binarizada
        """
        if method == 'otsu':
            _, binary = cv2.threshold(image, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        elif method == 'adaptive':
            binary = cv2.adaptiveThreshold(
                image, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
            )
        elif method == 'threshold':
            _, binary = cv2.threshold(image, 127, 255, cv2.THRESH_BINARY)
        else:
            raise ValueError(f"Método de binarização não suportado: {method}")
        
        logger.info(f"Imagem binarizada usando método: {method}")
        return binary
    
    def correct_skew(self, image: np.ndarray) -> np.ndarray:
        """
        Corrige a inclinação da imagem.
        
        Args:
            image: Imagem binarizada
            
        Returns:
            Imagem com inclinação corrigida
        """
        # Detecta linhas usando transformada de Hough
        edges = cv2.Canny(image, 50, 150, apertureSize=3)
        lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=100)
        
        if lines is not None:
            # Calcula ângulo médio das linhas detectadas
            angles = []
            for rho, theta in lines[:, 0]:
                angle = theta * 180 / np.pi - 90
                angles.append(angle)
            
            if angles:
                median_angle = np.median(angles)
                
                # Rotaciona a imagem
                height, width = image.shape[:2]
                center = (width // 2, height // 2)
                rotation_matrix = cv2.getRotationMatrix2D(center, median_angle, 1.0)
                corrected = cv2.warpAffine(image, rotation_matrix, (width, height), 
                                         flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
                
                logger.info(f"Inclinação corrigida: {median_angle:.2f} graus")
                return corrected
        
        logger.info("Nenhuma inclinação detectada")
        return image
    
    def morphological_operations(self, image: np.ndarray, operation: str = 'opening', 
                                kernel_size: int = 3) -> np.ndarray:
        """
        Aplica operações morfológicas.
        
        Args:
            image: Imagem binarizada
            operation: Tipo de operação ('opening', 'closing', 'erosion', 'dilation')
            kernel_size: Tamanho do elemento estruturante
            
        Returns:
            Imagem após operação morfológica
        """
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (kernel_size, kernel_size))
        
        if operation == 'opening':
            result = cv2.morphologyEx(image, cv2.MORPH_OPEN, kernel)
        elif operation == 'closing':
            result = cv2.morphologyEx(image, cv2.MORPH_CLOSE, kernel)
        elif operation == 'erosion':
            result = cv2.erode(image, kernel, iterations=1)
        elif operation == 'dilation':
            result = cv2.dilate(image, kernel, iterations=1)
        else:
            raise ValueError(f"Operação morfológica não suportada: {operation}")
        
        logger.info(f"Operação morfológica aplicada: {operation} (kernel: {kernel_size})")
        return result
    
    def preprocess_for_ocr(self, image_path: str, 
                          target_height: int = 800,
                          enhance_contrast_factor: float = 1.5,
                          denoise: bool = True,
                          binarization_method: str = 'otsu',
                          correct_skew_enabled: bool = True,
                          morphological_op: Optional[str] = 'opening') -> np.ndarray:
        """
        Pipeline completo de pré-processamento para OCR.
        
        Args:
            image_path: Caminho para a imagem
            target_height: Altura alvo para redimensionamento
            enhance_contrast_factor: Fator de melhoria do contraste
            denoise: Se deve aplicar filtro de ruído
            binarization_method: Método de binarização
            correct_skew_enabled: Se deve corrigir inclinação
            morphological_op: Operação morfológica a aplicar
            
        Returns:
            Imagem processada pronta para OCR
        """
        logger.info("Iniciando pipeline de pré-processamento")
        
        # 1. Carregar imagem
        image = self.load_image(image_path)
        
        # 2. Redimensionar
        image = self.resize_image(image, target_height)
        
        # 3. Converter para escala de cinza
        image = self.convert_to_grayscale(image)
        
        # 4. Melhorar contraste
        image = self.enhance_contrast(image, enhance_contrast_factor)
        
        # 5. Remover ruído
        if denoise:
            image = self.remove_noise(image)
        
        # 6. Binarizar
        image = self.binarize_image(image, binarization_method)
        
        # 7. Corrigir inclinação
        if correct_skew_enabled:
            image = self.correct_skew(image)
        
        # 8. Operações morfológicas
        if morphological_op:
            image = self.morphological_operations(image, morphological_op)
        
        self.processed_image = image
        logger.info("Pipeline de pré-processamento concluído")
        
        return image
    
    def save_processed_image(self, output_path: str) -> None:
        """
        Salva a imagem processada.
        
        Args:
            output_path: Caminho de saída
        """
        if self.processed_image is not None:
            cv2.imwrite(output_path, self.processed_image)
            logger.info(f"Imagem processada salva em: {output_path}")
        else:
            raise ValueError("Nenhuma imagem processada para salvar")
    
    def show_comparison(self) -> None:
        """
        Mostra comparação entre imagem original e processada.
        """
        if self.original_image is not None and self.processed_image is not None:
            import matplotlib.pyplot as plt
            
            fig, axes = plt.subplots(1, 2, figsize=(15, 6))
            
            # Imagem original
            original_rgb = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2RGB)
            axes[0].imshow(original_rgb)
            axes[0].set_title('Imagem Original')
            axes[0].axis('off')
            
            # Imagem processada
            axes[1].imshow(self.processed_image, cmap='gray')
            axes[1].set_title('Imagem Processada')
            axes[1].axis('off')
            
            plt.tight_layout()
            plt.show()
        else:
            logger.warning("Imagens não disponíveis para comparação")