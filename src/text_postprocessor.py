"""
Módulo para pós-processamento e normalização de texto extraído via OCR.
Inclui correção de erros comuns, normalização e limpeza do texto.
"""

import re
import string
import unicodedata
from typing import Dict, List, Optional, Tuple
import nltk
from unidecode import unidecode
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TextPostProcessor:
    """Classe para pós-processamento e normalização de texto OCR."""
    
    def __init__(self, download_nltk_data: bool = True):
        """
        Inicializa o pós-processador.
        
        Args:
            download_nltk_data: Se deve baixar dados do NLTK automaticamente
        """
        self.common_ocr_errors = self._load_common_ocr_errors()
        self.word_corrections = self._load_word_corrections()
        
        if download_nltk_data:
            self._download_nltk_data()
        
        logger.info("TextPostProcessor inicializado")
    
    def _download_nltk_data(self) -> None:
        """Baixa dados necessários do NLTK."""
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            logger.info("Baixando dados do NLTK...")
            nltk.download('punkt', quiet=True)
        
        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('stopwords', quiet=True)
    
    def _load_common_ocr_errors(self) -> Dict[str, str]:
        """
        Carrega mapeamento de erros comuns do OCR.
        
        Returns:
            Dicionário de correções de caracteres
        """
        return {
            # Confusões comuns de caracteres
            '0': 'O',  # Zero por O
            'l': 'I',  # l minúsculo por I maiúsculo
            '1': 'I',  # 1 por I
            '5': 'S',  # 5 por S
            '8': 'B',  # 8 por B
            'rn': 'm',  # rn por m
            'cl': 'd',  # cl por d
            'ri': 'n',  # ri por n
            'vv': 'w',  # vv por w
            'ii': 'ü',  # ii por ü
            # Caracteres especiais mal interpretados
            '|': 'I',
            '¡': 'i',
            '¿': '?',
            '§': 'S',
            '†': 't',
            '‡': 'f',
            # Acentos mal interpretados
            'á': 'a',
            'à': 'a',
            'ã': 'a',
            'â': 'a',
            'é': 'e',
            'ê': 'e',
            'í': 'i',
            'ó': 'o',
            'ô': 'o',
            'õ': 'o',
            'ú': 'u',
            'ü': 'u',
            'ç': 'c'
        }
    
    def _load_word_corrections(self) -> Dict[str, str]:
        """
        Carrega correções de palavras comuns.
        
        Returns:
            Dicionário de correções de palavras
        """
        return {
            # Palavras portuguesas comuns mal interpretadas
            'nao': 'não',
            'sao': 'são',
            'entao': 'então',
            'orgao': 'órgão',
            'funcao': 'função',
            'informacao': 'informação',
            'documentacao': 'documentação',
            'administracao': 'administração',
            'educacao': 'educação',
            'comunicacao': 'comunicação',
            'organizacao': 'organização',
            'participacao': 'participação',
            'configuracao': 'configuração',
            'demonstracao': 'demonstração',
            'documentaçao': 'documentação',
            'informaçao': 'informação',
            'configuraçao': 'configuração',
            # Palavras inglesas comuns
            'teh': 'the',
            'adn': 'and',
            'hte': 'the',
            'taht': 'that',
            'fro': 'for',
            'ofr': 'for',
            'mian': 'main',
            'amde': 'made',
            'form': 'from',
            'wiht': 'with',
            'thsi': 'this',
            'thier': 'their',
            'recieve': 'receive',
            'seperate': 'separate',
            'definately': 'definitely',
            'occured': 'occurred'
        }
    
    def remove_noise_characters(self, text: str) -> str:
        """
        Remove caracteres de ruído do texto.
        
        Args:
            text: Texto de entrada
            
        Returns:
            Texto limpo
        """
        # Remove caracteres de controle
        text = ''.join(char for char in text if unicodedata.category(char)[0] != 'C')
        
        # Remove caracteres especiais problemáticos
        noise_chars = ['†', '‡', '§', '¶', '•', '◦', '▪', '▫', '◘', '○', '●', '□', '■']
        for char in noise_chars:
            text = text.replace(char, '')
        
        # Remove múltiplos espaços
        text = re.sub(r'\s+', ' ', text)
        
        # Remove espaços no início e fim
        text = text.strip()
        
        logger.debug("Caracteres de ruído removidos")
        return text
    
    def fix_common_ocr_errors(self, text: str) -> str:
        """
        Corrige erros comuns do OCR.
        
        Args:
            text: Texto com possíveis erros
            
        Returns:
            Texto com correções aplicadas
        """
        corrected_text = text
        
        # Aplica correções de caracteres
        for wrong, correct in self.common_ocr_errors.items():
            corrected_text = corrected_text.replace(wrong, correct)
        
        logger.debug("Erros comuns de OCR corrigidos")
        return corrected_text
    
    def fix_word_errors(self, text: str) -> str:
        """
        Corrige erros de palavras específicas.
        
        Args:
            text: Texto com possíveis erros de palavras
            
        Returns:
            Texto com palavras corrigidas
        """
        words = text.split()
        corrected_words = []
        
        for word in words:
            # Remove pontuação para comparação
            clean_word = word.strip(string.punctuation).lower()
            
            if clean_word in self.word_corrections:
                # Preserva capitalização original
                if word[0].isupper():
                    corrected = self.word_corrections[clean_word].capitalize()
                else:
                    corrected = self.word_corrections[clean_word]
                
                # Preserva pontuação
                punctuation = ''.join(c for c in word if c in string.punctuation)
                corrected_words.append(corrected + punctuation)
            else:
                corrected_words.append(word)
        
        logger.debug("Erros de palavras corrigidos")
        return ' '.join(corrected_words)
    
    def normalize_whitespace(self, text: str) -> str:
        """
        Normaliza espaços em branco.
        
        Args:
            text: Texto de entrada
            
        Returns:
            Texto com espaços normalizados
        """
        # Remove espaços extras
        text = re.sub(r'\s+', ' ', text)
        
        # Corrige espaços antes de pontuação
        text = re.sub(r'\s+([,.;:!?])', r'\1', text)
        
        # Adiciona espaço após pontuação se necessário
        text = re.sub(r'([,.;:!?])([A-Za-z])', r'\1 \2', text)
        
        # Remove espaços no início e fim
        text = text.strip()
        
        logger.debug("Espaços em branco normalizados")
        return text
    
    def fix_line_breaks(self, text: str) -> str:
        """
        Corrige quebras de linha problemáticas.
        
        Args:
            text: Texto com quebras de linha
            
        Returns:
            Texto com quebras corrigidas
        """
        # Remove quebras de linha no meio de palavras (hifenização)
        text = re.sub(r'-\s*\n\s*', '', text)
        
        # Substitui quebras de linha simples por espaços
        text = re.sub(r'(?<!\n)\n(?!\n)', ' ', text)
        
        # Preserva quebras de linha duplas (parágrafos)
        text = re.sub(r'\n\n+', '\n\n', text)
        
        logger.debug("Quebras de linha corrigidas")
        return text
    
    def remove_accents(self, text: str) -> str:
        """
        Remove acentos do texto.
        
        Args:
            text: Texto com acentos
            
        Returns:
            Texto sem acentos
        """
        return unidecode(text)
    
    def normalize_case(self, text: str, method: str = 'sentence') -> str:
        """
        Normaliza maiúsculas e minúsculas.
        
        Args:
            text: Texto de entrada
            method: Método de normalização ('lower', 'upper', 'title', 'sentence')
            
        Returns:
            Texto com caso normalizado
        """
        if method == 'lower':
            return text.lower()
        elif method == 'upper':
            return text.upper()
        elif method == 'title':
            return text.title()
        elif method == 'sentence':
            # Capitaliza primeira letra de cada sentença
            sentences = re.split(r'([.!?]+)', text)
            normalized = []
            
            for i, sentence in enumerate(sentences):
                if i % 2 == 0 and sentence.strip():  # Texto da sentença
                    sentence = sentence.strip()
                    if sentence:
                        sentence = sentence[0].upper() + sentence[1:].lower()
                normalized.append(sentence)
            
            return ''.join(normalized)
        else:
            return text
    
    def extract_numbers(self, text: str) -> List[str]:
        """
        Extrai números do texto.
        
        Args:
            text: Texto de entrada
            
        Returns:
            Lista de números encontrados
        """
        # Padrões para diferentes tipos de números
        patterns = [
            r'\b\d+\.\d+\b',  # Decimais
            r'\b\d+,\d+\b',   # Decimais com vírgula
            r'\b\d+\b',       # Inteiros
            r'\b\d{2}/\d{2}/\d{4}\b',  # Datas
            r'\b\d{2}-\d{2}-\d{4}\b',  # Datas com hífen
            r'\b\d+%\b',      # Porcentagens
        ]
        
        numbers = []
        for pattern in patterns:
            numbers.extend(re.findall(pattern, text))
        
        return list(set(numbers))  # Remove duplicatas
    
    def extract_emails(self, text: str) -> List[str]:
        """
        Extrai endereços de email do texto.
        
        Args:
            text: Texto de entrada
            
        Returns:
            Lista de emails encontrados
        """
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        return emails
    
    def extract_phone_numbers(self, text: str) -> List[str]:
        """
        Extrai números de telefone do texto.
        
        Args:
            text: Texto de entrada
            
        Returns:
            Lista de telefones encontrados
        """
        # Padrões brasileiros
        patterns = [
            r'\(\d{2}\)\s*\d{4,5}-?\d{4}',  # (11) 99999-9999
            r'\d{2}\s*\d{4,5}-?\d{4}',      # 11 99999-9999
            r'\+55\s*\d{2}\s*\d{4,5}-?\d{4}',  # +55 11 99999-9999
        ]
        
        phones = []
        for pattern in patterns:
            phones.extend(re.findall(pattern, text))
        
        return phones
    
    def split_into_sentences(self, text: str) -> List[str]:
        """
        Divide texto em sentenças.
        
        Args:
            text: Texto de entrada
            
        Returns:
            Lista de sentenças
        """
        try:
            from nltk.tokenize import sent_tokenize
            sentences = sent_tokenize(text, language='portuguese')
            return [s.strip() for s in sentences if s.strip()]
        except Exception as e:
            logger.warning(f"Erro na tokenização NLTK: {e}. Usando fallback.")
            # Fallback simples
            sentences = re.split(r'[.!?]+', text)
            return [s.strip() for s in sentences if s.strip()]
    
    def split_into_words(self, text: str) -> List[str]:
        """
        Divide texto em palavras.
        
        Args:
            text: Texto de entrada
            
        Returns:
            Lista de palavras
        """
        try:
            from nltk.tokenize import word_tokenize
            words = word_tokenize(text, language='portuguese')
            return [w for w in words if w.isalnum()]
        except Exception as e:
            logger.warning(f"Erro na tokenização NLTK: {e}. Usando fallback.")
            # Fallback simples
            words = re.findall(r'\b\w+\b', text)
            return words
    
    def calculate_confidence_metrics(self, text: str) -> Dict:
        """
        Calcula métricas de confiança do texto.
        
        Args:
            text: Texto processado
            
        Returns:
            Dicionário com métricas
        """
        if not text.strip():
            return {
                'word_count': 0,
                'character_count': 0,
                'sentence_count': 0,
                'avg_word_length': 0,
                'special_char_ratio': 0,
                'uppercase_ratio': 0,
                'digit_ratio': 0
            }
        
        words = self.split_into_words(text)
        sentences = self.split_into_sentences(text)
        
        # Contadores
        word_count = len(words)
        char_count = len(text)
        sentence_count = len(sentences)
        
        # Médias
        avg_word_length = sum(len(word) for word in words) / max(word_count, 1)
        
        # Proporções
        special_chars = sum(1 for c in text if not c.isalnum() and not c.isspace())
        special_char_ratio = special_chars / max(char_count, 1)
        
        uppercase_chars = sum(1 for c in text if c.isupper())
        uppercase_ratio = uppercase_chars / max(char_count, 1)
        
        digit_chars = sum(1 for c in text if c.isdigit())
        digit_ratio = digit_chars / max(char_count, 1)
        
        return {
            'word_count': word_count,
            'character_count': char_count,
            'sentence_count': sentence_count,
            'avg_word_length': round(avg_word_length, 2),
            'special_char_ratio': round(special_char_ratio, 3),
            'uppercase_ratio': round(uppercase_ratio, 3),
            'digit_ratio': round(digit_ratio, 3)
        }
    
    def process_text_complete(self, text: str,
                            remove_accents: bool = False,
                            normalize_case_method: str = 'sentence',
                            fix_line_breaks: bool = True) -> Dict:
        """
        Pipeline completo de pós-processamento.
        
        Args:
            text: Texto bruto do OCR
            remove_accents: Se deve remover acentos
            normalize_case_method: Método de normalização de maiúsculas
            fix_line_breaks: Se deve corrigir quebras de linha
            
        Returns:
            Dicionário com texto processado e métricas
        """
        logger.info("Iniciando pipeline de pós-processamento")
        
        original_text = text
        
        # 1. Remove caracteres de ruído
        text = self.remove_noise_characters(text)
        
        # 2. Corrige quebras de linha
        if fix_line_breaks:
            text = self.fix_line_breaks(text)
        
        # 3. Corrige erros comuns do OCR
        text = self.fix_common_ocr_errors(text)
        
        # 4. Corrige palavras específicas
        text = self.fix_word_errors(text)
        
        # 5. Normaliza espaços em branco
        text = self.normalize_whitespace(text)
        
        # 6. Remove acentos se solicitado
        if remove_accents:
            text = self.remove_accents(text)
        
        # 7. Normaliza maiúsculas/minúsculas
        text = self.normalize_case(text, normalize_case_method)
        
        # 8. Extrai informações úteis
        numbers = self.extract_numbers(text)
        emails = self.extract_emails(text)
        phones = self.extract_phone_numbers(text)
        
        # 9. Calcula métricas
        metrics = self.calculate_confidence_metrics(text)
        
        result = {
            'original_text': original_text,
            'processed_text': text,
            'extracted_info': {
                'numbers': numbers,
                'emails': emails,
                'phone_numbers': phones
            },
            'metrics': metrics,
            'processing_steps': [
                'noise_removal',
                'line_break_correction' if fix_line_breaks else 'line_break_skipped',
                'ocr_error_correction',
                'word_correction',
                'whitespace_normalization',
                'accent_removal' if remove_accents else 'accent_preservation',
                f'case_normalization_{normalize_case_method}'
            ]
        }
        
        logger.info(f"Pipeline concluído. Palavras: {metrics['word_count']}, "
                   f"Sentenças: {metrics['sentence_count']}")
        
        return result
    
    def save_processed_text(self, processed_result: Dict, output_path: str) -> None:
        """
        Salva texto processado em arquivo.
        
        Args:
            processed_result: Resultado do processamento
            output_path: Caminho para salvar
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(processed_result['processed_text'])
            logger.info(f"Texto processado salvo em: {output_path}")
        except Exception as e:
            logger.error(f"Erro ao salvar texto: {e}")
    
    def save_processing_report(self, processed_result: Dict, output_path: str) -> None:
        """
        Salva relatório completo do processamento.
        
        Args:
            processed_result: Resultado do processamento
            output_path: Caminho para salvar o relatório
        """
        try:
            import json
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(processed_result, f, ensure_ascii=False, indent=2)
            logger.info(f"Relatório de processamento salvo em: {output_path}")
        except Exception as e:
            logger.error(f"Erro ao salvar relatório: {e}")