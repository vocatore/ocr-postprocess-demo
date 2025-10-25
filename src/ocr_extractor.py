"""
Módulo para extração de texto de imagens usando Tesseract OCR.
Suporta múltiplos idiomas e configurações personalizadas.
"""

import pytesseract
import cv2
import numpy as np
from PIL import Image
from typing import Dict, List, Optional, Tuple
import logging
import json
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OCRExtractor:
    """Classe para extração de texto usando Tesseract OCR."""
    
    def __init__(self, tesseract_path: Optional[str] = None):
        """
        Inicializa o extrator OCR.
        
        Args:
            tesseract_path: Caminho personalizado para o executável do Tesseract
        """
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        
        self.supported_languages = self._get_supported_languages()
        logger.info(f"OCR Extractor inicializado. Idiomas suportados: {len(self.supported_languages)}")
    
    def _get_supported_languages(self) -> List[str]:
        """
        Obtém lista de idiomas suportados pelo Tesseract.
        
        Returns:
            Lista de códigos de idiomas
        """
        try:
            langs = pytesseract.get_languages()
            return langs
        except Exception as e:
            logger.warning(f"Não foi possível obter idiomas suportados: {e}")
            return ['eng', 'por']  # Fallback para inglês e português
    
    def extract_text_simple(self, image: np.ndarray, language: str = 'por') -> str:
        """
        Extrai texto simples da imagem.
        
        Args:
            image: Imagem processada
            language: Código do idioma (por, eng, etc.)
            
        Returns:
            Texto extraído
        """
        try:
            # Converte numpy array para PIL Image se necessário
            if isinstance(image, np.ndarray):
                pil_image = Image.fromarray(image)
            else:
                pil_image = image
            
            # Configura o idioma
            lang_config = f'-l {language}'
            
            text = pytesseract.image_to_string(pil_image, config=lang_config)
            
            logger.info(f"Texto extraído com sucesso (idioma: {language})")
            return text.strip()
            
        except Exception as e:
            logger.error(f"Erro na extração de texto: {e}")
            return ""
    
    def extract_text_with_confidence(self, image: np.ndarray, 
                                   language: str = 'por',
                                   min_confidence: float = 30.0) -> Dict:
        """
        Extrai texto com informações de confiança.
        
        Args:
            image: Imagem processada
            language: Código do idioma
            min_confidence: Confiança mínima (0-100)
            
        Returns:
            Dicionário com texto e métricas de confiança
        """
        try:
            # Converte numpy array para PIL Image se necessário
            if isinstance(image, np.ndarray):
                pil_image = Image.fromarray(image)
            else:
                pil_image = image
            
            # Extrai dados detalhados
            data = pytesseract.image_to_data(pil_image, lang=language, output_type=pytesseract.Output.DICT)
            
            # Filtra palavras com confiança suficiente
            filtered_words = []
            confidences = []
            
            for i, confidence in enumerate(data['conf']):
                if confidence > min_confidence:
                    word = data['text'][i].strip()
                    if word:  # Ignora strings vazias
                        filtered_words.append(word)
                        confidences.append(confidence)
            
            # Calcula métricas
            avg_confidence = np.mean(confidences) if confidences else 0
            text = ' '.join(filtered_words)
            
            result = {
                'text': text,
                'average_confidence': avg_confidence,
                'word_count': len(filtered_words),
                'min_confidence_used': min_confidence,
                'language': language,
                'individual_confidences': confidences
            }
            
            logger.info(f"Texto extraído com confiança média: {avg_confidence:.2f}%")
            return result
            
        except Exception as e:
            logger.error(f"Erro na extração com confiança: {e}")
            return {
                'text': '',
                'average_confidence': 0,
                'word_count': 0,
                'min_confidence_used': min_confidence,
                'language': language,
                'individual_confidences': []
            }
    
    def extract_text_with_boxes(self, image: np.ndarray, language: str = 'por') -> Dict:
        """
        Extrai texto com coordenadas das caixas delimitadoras.
        
        Args:
            image: Imagem processada
            language: Código do idioma
            
        Returns:
            Dicionário com texto e coordenadas das palavras
        """
        try:
            # Converte numpy array para PIL Image se necessário
            if isinstance(image, np.ndarray):
                pil_image = Image.fromarray(image)
            else:
                pil_image = image
            
            # Extrai dados com coordenadas
            data = pytesseract.image_to_data(pil_image, lang=language, output_type=pytesseract.Output.DICT)
            
            words_with_boxes = []
            full_text = []
            
            for i in range(len(data['text'])):
                word = data['text'][i].strip()
                confidence = data['conf'][i]
                
                if word and confidence > 0:
                    word_info = {
                        'text': word,
                        'confidence': confidence,
                        'left': data['left'][i],
                        'top': data['top'][i],
                        'width': data['width'][i],
                        'height': data['height'][i],
                        'right': data['left'][i] + data['width'][i],
                        'bottom': data['top'][i] + data['height'][i]
                    }
                    words_with_boxes.append(word_info)
                    full_text.append(word)
            
            result = {
                'full_text': ' '.join(full_text),
                'words_with_boxes': words_with_boxes,
                'total_words': len(words_with_boxes),
                'language': language
            }
            
            logger.info(f"Extraídas {len(words_with_boxes)} palavras com coordenadas")
            return result
            
        except Exception as e:
            logger.error(f"Erro na extração com caixas: {e}")
            return {
                'full_text': '',
                'words_with_boxes': [],
                'total_words': 0,
                'language': language
            }
    
    def extract_text_multiple_languages(self, image: np.ndarray, 
                                      languages: List[str] = ['por', 'eng']) -> Dict:
        """
        Extrai texto experimentando múltiplos idiomas.
        
        Args:
            image: Imagem processada
            languages: Lista de códigos de idiomas para testar
            
        Returns:
            Dicionário com resultados para cada idioma
        """
        results = {}
        
        for lang in languages:
            if lang in self.supported_languages:
                try:
                    result = self.extract_text_with_confidence(image, lang)
                    results[lang] = result
                    logger.info(f"Extração para {lang}: {result['average_confidence']:.2f}% confiança")
                except Exception as e:
                    logger.error(f"Erro ao extrair texto em {lang}: {e}")
                    results[lang] = {
                        'text': '',
                        'average_confidence': 0,
                        'error': str(e)
                    }
            else:
                logger.warning(f"Idioma {lang} não suportado")
                results[lang] = {
                    'text': '',
                    'average_confidence': 0,
                    'error': f"Idioma {lang} não suportado"
                }
        
        # Determina melhor resultado
        best_lang = max(results.keys(), 
                       key=lambda x: results[x].get('average_confidence', 0))
        
        return {
            'results_by_language': results,
            'best_language': best_lang,
            'best_result': results[best_lang],
            'languages_tested': languages
        }
    
    def extract_with_custom_config(self, image: np.ndarray, 
                                 custom_config: str,
                                 language: str = 'por') -> str:
        """
        Extrai texto com configuração personalizada do Tesseract.
        
        Args:
            image: Imagem processada
            custom_config: String de configuração do Tesseract
            language: Código do idioma
            
        Returns:
            Texto extraído
        """
        try:
            # Converte numpy array para PIL Image se necessário
            if isinstance(image, np.ndarray):
                pil_image = Image.fromarray(image)
            else:
                pil_image = image
            
            # Combina idioma com configuração personalizada
            full_config = f'-l {language} {custom_config}'
            
            text = pytesseract.image_to_string(pil_image, config=full_config)
            
            logger.info(f"Texto extraído com configuração personalizada: {custom_config}")
            return text.strip()
            
        except Exception as e:
            logger.error(f"Erro na extração com configuração personalizada: {e}")
            return ""
    
    def extract_numbers_only(self, image: np.ndarray, language: str = 'por') -> str:
        """
        Extrai apenas números da imagem.
        
        Args:
            image: Imagem processada
            language: Código do idioma
            
        Returns:
            Apenas os números encontrados
        """
        config = f'-l {language} --psm 6 -c tessedit_char_whitelist=0123456789'
        return self.extract_with_custom_config(image, config, language)
    
    def extract_text_lines(self, image: np.ndarray, language: str = 'por') -> List[Dict]:
        """
        Extrai texto organizando por linhas.
        
        Args:
            image: Imagem processada
            language: Código do idioma
            
        Returns:
            Lista de dicionários com informações de cada linha
        """
        try:
            # Converte numpy array para PIL Image se necessário
            if isinstance(image, np.ndarray):
                pil_image = Image.fromarray(image)
            else:
                pil_image = image
            
            # Extrai dados com informações de linha
            data = pytesseract.image_to_data(pil_image, lang=language, output_type=pytesseract.Output.DICT)
            
            lines = {}
            
            for i in range(len(data['text'])):
                word = data['text'][i].strip()
                if word and data['conf'][i] > 0:
                    line_num = data['line_num'][i]
                    
                    if line_num not in lines:
                        lines[line_num] = {
                            'text': [],
                            'confidences': [],
                            'bbox': {
                                'left': data['left'][i],
                                'top': data['top'][i],
                                'right': data['left'][i] + data['width'][i],
                                'bottom': data['top'][i] + data['height'][i]
                            }
                        }
                    
                    lines[line_num]['text'].append(word)
                    lines[line_num]['confidences'].append(data['conf'][i])
                    
                    # Atualiza bounding box da linha
                    bbox = lines[line_num]['bbox']
                    bbox['left'] = min(bbox['left'], data['left'][i])
                    bbox['top'] = min(bbox['top'], data['top'][i])
                    bbox['right'] = max(bbox['right'], data['left'][i] + data['width'][i])
                    bbox['bottom'] = max(bbox['bottom'], data['top'][i] + data['height'][i])
            
            # Formata resultado
            result_lines = []
            for line_num in sorted(lines.keys()):
                line_data = lines[line_num]
                result_lines.append({
                    'line_number': line_num,
                    'text': ' '.join(line_data['text']),
                    'average_confidence': np.mean(line_data['confidences']),
                    'word_count': len(line_data['text']),
                    'bounding_box': line_data['bbox']
                })
            
            logger.info(f"Extraídas {len(result_lines)} linhas de texto")
            return result_lines
            
        except Exception as e:
            logger.error(f"Erro na extração por linhas: {e}")
            return []
    
    def save_extraction_report(self, extraction_result: Dict, output_path: str) -> None:
        """
        Salva relatório detalhado da extração.
        
        Args:
            extraction_result: Resultado da extração
            output_path: Caminho para salvar o relatório
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(extraction_result, f, ensure_ascii=False, indent=2)
            logger.info(f"Relatório de extração salvo em: {output_path}")
        except Exception as e:
            logger.error(f"Erro ao salvar relatório: {e}")
    
    def visualize_text_boxes(self, image: np.ndarray, words_with_boxes: List[Dict], 
                           output_path: Optional[str] = None) -> np.ndarray:
        """
        Visualiza as caixas delimitadoras do texto detectado.
        
        Args:
            image: Imagem original
            words_with_boxes: Lista de palavras com coordenadas
            output_path: Caminho para salvar a imagem (opcional)
            
        Returns:
            Imagem com caixas delimitadoras desenhadas
        """
        # Cria cópia da imagem
        if len(image.shape) == 2:  # Escala de cinza
            vis_image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        else:
            vis_image = image.copy()
        
        # Desenha caixas para cada palavra
        for word_info in words_with_boxes:
            left = word_info['left']
            top = word_info['top']
            right = word_info['right']
            bottom = word_info['bottom']
            confidence = word_info['confidence']
            
            # Cor baseada na confiança (verde = alta, vermelha = baixa)
            if confidence > 80:
                color = (0, 255, 0)  # Verde
            elif confidence > 60:
                color = (0, 255, 255)  # Amarelo
            else:
                color = (0, 0, 255)  # Vermelho
            
            # Desenha retângulo
            cv2.rectangle(vis_image, (left, top), (right, bottom), color, 2)
            
            # Adiciona texto com confiança
            label = f"{confidence:.0f}%"
            cv2.putText(vis_image, label, (left, top - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        
        # Salva se caminho fornecido
        if output_path:
            cv2.imwrite(output_path, vis_image)
            logger.info(f"Visualização salva em: {output_path}")
        
        return vis_image