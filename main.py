#!/usr/bin/env python3
"""
Script principal para demonstrar o pipeline completo de OCR com pré e pós-processamento.
Integra todos os módulos desenvolvidos para processamento de imagem, OCR e normalização de texto.
"""

import sys
import os
import argparse
import json
from pathlib import Path
from typing import Dict, Optional
import logging

# Adiciona o diretório src ao path para importar os módulos
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

try:
    from src.image_preprocessor import ImagePreprocessor
    from src.ocr_extractor import OCRExtractor
    from src.text_postprocessor import TextPostProcessor
except ImportError:
    # Fallback se executado do diretório src
    from image_preprocessor import ImagePreprocessor
    from ocr_extractor import OCRExtractor
    from text_postprocessor import TextPostProcessor

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('ocr_pipeline.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)


class OCRPipeline:
    """Pipeline completo de OCR com pré e pós-processamento."""
    
    def __init__(self, tesseract_path: Optional[str] = None):
        """
        Inicializa o pipeline OCR.
        
        Args:
            tesseract_path: Caminho personalizado para o Tesseract (opcional)
        """
        self.image_processor = ImagePreprocessor()
        self.ocr_extractor = OCRExtractor(tesseract_path)
        self.text_processor = TextPostProcessor()
        
        logger.info("Pipeline OCR inicializado com sucesso")
    
    def process_image_simple(self, image_path: str, 
                           language: str = 'por',
                           output_dir: Optional[str] = None) -> Dict:
        """
        Processa uma imagem com configurações padrão.
        
        Args:
            image_path: Caminho para a imagem
            language: Idioma para OCR
            output_dir: Diretório para salvar resultados
            
        Returns:
            Dicionário com todos os resultados
        """
        logger.info(f"Iniciando processamento simples de: {image_path}")
        
        # Prepara diretório de saída
        if output_dir:
            output_path = Path(output_dir)
            output_path.mkdir(parents=True, exist_ok=True)
        else:
            output_path = Path(image_path).parent / "output"
            output_path.mkdir(exist_ok=True)
        
        # 1. Pré-processamento da imagem
        logger.info("Etapa 1: Pré-processamento da imagem")
        processed_image = self.image_processor.preprocess_for_ocr(image_path)
        
        # Salva imagem processada
        processed_image_path = output_path / f"processed_{Path(image_path).stem}.png"
        self.image_processor.save_processed_image(str(processed_image_path))
        
        # 2. Extração de texto
        logger.info("Etapa 2: Extração de texto via OCR")
        ocr_result = self.ocr_extractor.extract_text_with_confidence(
            processed_image, language=language
        )
        
        # 3. Pós-processamento do texto
        logger.info("Etapa 3: Pós-processamento e normalização")
        text_result = self.text_processor.process_text_complete(
            ocr_result['text']
        )
        
        # Compila resultado final
        final_result = {
            'input_image': image_path,
            'processed_image': str(processed_image_path),
            'language': language,
            'ocr_extraction': ocr_result,
            'text_processing': text_result,
            'final_text': text_result['processed_text'],
            'processing_summary': {
                'image_dimensions': processed_image.shape if processed_image is not None else None,
                'extraction_confidence': ocr_result['average_confidence'],
                'word_count': text_result['metrics']['word_count'],
                'sentence_count': text_result['metrics']['sentence_count']
            }
        }
        
        # Salva resultados
        self._save_results(final_result, output_path, Path(image_path).stem)
        
        logger.info("Processamento simples concluído com sucesso")
        return final_result
    
    def _save_results(self, result: Dict, output_path: Path, filename: str, advanced: bool = False):
        """
        Salva os resultados do processamento.
        
        Args:
            result: Dicionário com resultados
            output_path: Caminho para salvar
            filename: Nome base do arquivo
            advanced: Se é processamento avançado
        """
        # Salva texto limpo
        text_path = output_path / f"{filename}_text.txt"
        with open(text_path, 'w', encoding='utf-8') as f:
            f.write(result['final_text'])
        
        # Salva relatório completo
        report_suffix = "_advanced_report.json" if advanced else "_report.json"
        report_path = output_path / f"{filename}{report_suffix}"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Resultados salvos em: {output_path}")


def main():
    """Função principal para execução via linha de comando."""
    parser = argparse.ArgumentParser(
        description='Pipeline de OCR com pré e pós-processamento',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  # Processamento simples
  python main.py image.jpg
  
  # Especificar idioma
  python main.py image.jpg --language eng
  
  # Diretório de saída personalizado
  python main.py image.jpg --output ./resultados
        """
    )
    
    # Argumentos principais
    parser.add_argument('input', help='Caminho da imagem')
    parser.add_argument('--language', '-l', default='por', 
                       help='Idioma para OCR (padrão: por)')
    parser.add_argument('--output', '-o', 
                       help='Diretório de saída (padrão: ./output)')
    parser.add_argument('--tesseract-path', 
                       help='Caminho personalizado para Tesseract')
    
    # Configurações de debug
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Modo verboso')
    parser.add_argument('--show-images', action='store_true',
                       help='Mostra imagens processadas')
    
    args = parser.parse_args()
    
    # Configura logging
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        # Inicializa pipeline
        pipeline = OCRPipeline(args.tesseract_path)
        
        # Processamento simples
        result = pipeline.process_image_simple(
            args.input,
            language=args.language,
            output_dir=args.output
        )
        
        print(f"\nProcessamento concluído:")
        print(f"  Imagem: {result['input_image']}")
        print(f"  Confiança: {result['processing_summary']['extraction_confidence']:.1f}%")
        print(f"  Palavras: {result['processing_summary']['word_count']}")
        print(f"  Sentenças: {result['processing_summary']['sentence_count']}")
        print(f"\nTexto extraído:")
        print("-" * 50)
        print(result['final_text'])
        print("-" * 50)
    
        # Mostra imagens se solicitado
        if args.show_images:
            pipeline.image_processor.show_comparison()
            
    except KeyboardInterrupt:
        logger.info("Operação cancelada pelo usuário")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Erro durante execução: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()