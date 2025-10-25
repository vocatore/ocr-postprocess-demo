"""
Exemplo de uso do pipeline OCR.
Demonstra como usar os módulos individualmente e em conjunto.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from image_preprocessor import ImagePreprocessor
from ocr_extractor import OCRExtractor
from text_postprocessor import TextPostProcessor


def exemplo_basico():
    """Exemplo básico de uso do pipeline."""
    print("=== Exemplo Básico ===")
    
    # Inicializa os módulos
    image_processor = ImagePreprocessor()
    ocr_extractor = OCRExtractor()
    text_processor = TextPostProcessor()
    
    # Caminho da imagem (substitua por uma imagem real)
    image_path = "exemplo.jpg"
    
    try:
        # 1. Pré-processamento
        print("1. Pré-processando imagem...")
        processed_image = image_processor.preprocess_for_ocr(image_path)
        
        # 2. OCR
        print("2. Extraindo texto...")
        ocr_result = ocr_extractor.extract_text_with_confidence(processed_image)
        print(f"   Confiança média: {ocr_result['average_confidence']:.1f}%")
        
        # 3. Pós-processamento
        print("3. Processando texto...")
        text_result = text_processor.process_text_complete(ocr_result['text'])
        
        # Resultado final
        print("\n=== RESULTADO FINAL ===")
        print(text_result['processed_text'])
        
        # Informações extraídas
        info = text_result['extracted_info']
        if info['numbers']:
            print(f"\nNúmeros encontrados: {info['numbers']}")
        if info['emails']:
            print(f"Emails encontrados: {info['emails']}")
        if info['phone_numbers']:
            print(f"Telefones encontrados: {info['phone_numbers']}")
            
    except FileNotFoundError:
        print(f"Arquivo não encontrado: {image_path}")
        print("Coloque uma imagem chamada 'exemplo.jpg' neste diretório para testar.")
    except Exception as e:
        print(f"Erro: {e}")


def exemplo_configuracoes_avancadas():
    """Exemplo com configurações avançadas."""
    print("\n=== Exemplo Avançado ===")
    
    image_processor = ImagePreprocessor()
    
    image_path = "exemplo.jpg"
    
    try:
        # Pré-processamento com configurações específicas
        processed_image = image_processor.preprocess_for_ocr(
            image_path,
            target_height=1200,                  # Maior resolução
            enhance_contrast_factor=2.0,         # Mais contraste
            binarization_method='adaptive',      # Binarização adaptiva
            correct_skew_enabled=True,          # Corrigir inclinação
            morphological_op='closing'          # Operação morfológica
        )
        
        print("Imagem processada com configurações avançadas!")
        
        # Salva imagem processada para visualização
        image_processor.save_processed_image("exemplo_processado.png")
        print("Imagem salva como: exemplo_processado.png")
        
    except FileNotFoundError:
        print(f"Arquivo não encontrado: {image_path}")
    except Exception as e:
        print(f"Erro: {e}")


def exemplo_multiplos_idiomas():
    """Exemplo testando múltiplos idiomas."""
    print("\n=== Exemplo Múltiplos Idiomas ===")
    
    ocr_extractor = OCRExtractor()
    
    # Simula uma imagem processada (substitua por imagem real)
    try:
        image_processor = ImagePreprocessor()
        processed_image = image_processor.preprocess_for_ocr("exemplo.jpg")
        
        # Testa múltiplos idiomas
        result = ocr_extractor.extract_text_multiple_languages(
            processed_image,
            languages=['por', 'eng', 'spa']
        )
        
        print("Resultados por idioma:")
        for lang, lang_result in result['results_by_language'].items():
            confidence = lang_result.get('average_confidence', 0)
            print(f"  {lang}: {confidence:.1f}% confiança")
        
        print(f"\nMelhor idioma: {result['best_language']}")
        
    except FileNotFoundError:
        print("Arquivo de exemplo não encontrado")
    except Exception as e:
        print(f"Erro: {e}")


if __name__ == "__main__":
    # Executa todos os exemplos
    exemplo_basico()
    exemplo_configuracoes_avancadas()
    exemplo_multiplos_idiomas()
    
    print("\n=== Dicas ===")
    print("1. Coloque uma imagem chamada 'exemplo.jpg' neste diretório")
    print("2. Execute: python exemplo_uso.py")
    print("3. Verifique os arquivos gerados na pasta")