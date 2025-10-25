"""
Script para testar a instalação e funcionamento básico dos módulos OCR.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def criar_imagem_teste():
    """Cria uma imagem simples com texto para testar o OCR."""
    # Cria uma imagem branca maior e com melhor resolução
    width, height = 1200, 400
    image = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(image)
    
    # Texto mais simples e claro
    texto = "Este e um teste de OCR.\nPara verificar o sistema."
    
    try:
        # Tenta usar uma fonte maior
        font = ImageFont.load_default()
    except:
        font = None
    
    # Desenha o texto com fonte maior e mais espaçamento
    draw.multiline_text((100, 150), texto, fill='black', font=font, spacing=40, 
                       align='left')
    
    # Salva a imagem
    image_path = 'teste_ocr.png'
    image.save(image_path)
    print(f"Imagem de teste criada: {image_path}")
    
    return image_path


def testar_modulos():
    """Testa se todos os módulos podem ser importados."""
    print("=== Testando Importações ===")
    
    try:
        from image_preprocessor import ImagePreprocessor
        print("✓ ImagePreprocessor importado com sucesso")
    except Exception as e:
        print(f"✗ Erro ao importar ImagePreprocessor: {e}")
        return False
    
    try:
        from ocr_extractor import OCRExtractor
        print("✓ OCRExtractor importado com sucesso")
    except Exception as e:
        print(f"✗ Erro ao importar OCRExtractor: {e}")
        return False
    
    try:
        from text_postprocessor import TextPostProcessor
        print("✓ TextPostProcessor importado com sucesso")
    except Exception as e:
        print(f"✗ Erro ao importar TextPostProcessor: {e}")
        return False
    
    return True


def testar_pipeline_completo():
    """Testa o pipeline completo com uma imagem gerada."""
    print("\n=== Testando Pipeline Completo ===")
    
    try:
        # Importa os módulos
        from image_preprocessor import ImagePreprocessor
        from ocr_extractor import OCRExtractor
        from text_postprocessor import TextPostProcessor
        
        # Cria imagem de teste
        image_path = criar_imagem_teste()
        
        # Inicializa os módulos
        image_processor = ImagePreprocessor()
        ocr_extractor = OCRExtractor()
        text_processor = TextPostProcessor()
        
        print("1. Processando imagem...")
        # Processa a imagem
        processed_image = image_processor.preprocess_for_ocr(image_path)
        print("   ✓ Imagem processada")
        
        print("2. Extraindo texto...")
        # Extrai texto com configurações otimizadas
        ocr_result = ocr_extractor.extract_text_with_confidence(
            processed_image,
            language='por',
            min_confidence=20.0  # Reduz a confiança mínima para capturar mais texto
        )
        texto_extraido = ocr_result['text']
        print(f"   ✓ Texto extraído: '{texto_extraido[:50]}...'")
        
        print("3. Pós-processando texto...")
        # Pós-processa texto
        text_result = text_processor.process_text_complete(texto_extraido)
        final_text = text_result['processed_text']
        print(f"   ✓ Texto final: '{final_text[:50]}...'")
        
        print("\n=== RESULTADO DO TESTE ===")
        print(f"Texto original esperado: 'Este e um teste de OCR'")
        print(f"Texto extraído: '{final_text}'")
        
        # Verifica se pelo menos algumas palavras foram detectadas
        palavras_esperadas = ['teste', 'OCR', 'sistema', 'Este']
        palavras_encontradas = [p for p in palavras_esperadas if p.lower() in final_text.lower()]
        
        if len(palavras_encontradas) >= 2:  # Pelo menos 2 palavras corretas
            print(f"✓ Palavras detectadas corretamente: {palavras_encontradas}")
            print("✓ TESTE PASSOU!")
            return True
        else:
            print("⚠ Algumas palavras não foram detectadas corretamente")
            print(f"⚠ Confiança média do OCR: {ocr_result['average_confidence']:.1f}%")
            print("⚠ Pode ser necessário ajustar configurações do OCR")
            return False
            
    except Exception as e:
        print(f"✗ Erro no teste: {e}")
        print("✗ TESTE FALHOU!")
        return False


def verificar_tesseract():
    """Verifica se o Tesseract está instalado e acessível."""
    print("\n=== Verificando Tesseract ===")
    
    try:
        import pytesseract
        
        # Tenta configurar o caminho do Tesseract no Windows
        tesseract_paths = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
            "tesseract"  # Se estiver no PATH
        ]
        
        tesseract_found = False
        for path in tesseract_paths:
            try:
                pytesseract.pytesseract.tesseract_cmd = path
                version = pytesseract.get_tesseract_version()
                print(f"✓ Tesseract encontrado: versão {version}")
                print(f"✓ Caminho: {path}")
                tesseract_found = True
                break
            except:
                continue
        
        if not tesseract_found:
            raise Exception("Tesseract não encontrado em nenhum caminho padrão")
        
        # Tenta obter idiomas disponíveis
        languages = pytesseract.get_languages()
        print(f"✓ Idiomas disponíveis: {', '.join(languages[:10])}...")
        
        if 'por' in languages:
            print("✓ Português (por) disponível")
        else:
            print("⚠ Português (por) não encontrado - você pode precisar instalar")
            
        return True
        
    except Exception as e:
        print(f"✗ Erro ao verificar Tesseract: {e}")
        print("✗ Tesseract pode não estar instalado ou configurado corretamente")
        print("  Instruções de instalação:")
        print("  - Windows: https://github.com/UB-Mannheim/tesseract/wiki")
        print("  - macOS: brew install tesseract")
        print("  - Ubuntu: sudo apt install tesseract-ocr")
        return False


def main():
    """Executa todos os testes."""
    print("🔍 TESTE DE INSTALAÇÃO - OCR POSTPROCESS DEMO")
    print("=" * 50)
    
    # Testa importações
    if not testar_modulos():
        print("\n❌ Falha nos testes de importação")
        return
    
    # Verifica Tesseract
    tesseract_ok = verificar_tesseract()
    
    if tesseract_ok:
        # Testa pipeline completo
        if testar_pipeline_completo():
            print("\n🎉 TODOS OS TESTES PASSARAM!")
            print("✅ O sistema está funcionando corretamente")
        else:
            print("\n⚠️  TESTES PARCIALMENTE FUNCIONAIS")
            print("O sistema está instalado mas pode precisar de ajustes")
    else:
        print("\n❌ TESSERACT NÃO CONFIGURADO")
        print("Instale e configure o Tesseract para usar o sistema")
    
    print("\n" + "=" * 50)
    print("Teste concluído!")


if __name__ == "__main__":
    main()