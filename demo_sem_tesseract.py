"""
Demo do projeto OCR sem Tesseract - apenas para demonstração
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from src.image_preprocessor import ImagePreprocessor
from src.text_postprocessor import TextPostProcessor


def criar_imagem_demo():
    """Cria uma imagem de demonstração com texto."""
    # Cria uma imagem com texto
    width, height = 800, 300
    image = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(image)
    
    # Texto de exemplo
    texto = """Este é um documento de exemplo para OCR.
    
Contém informações como:
- Email: exemplo@email.com  
- Telefone: (11) 99999-9999
- Números: 123.45 e 67.89
- Data: 24/10/2025

O sistema pode extrair e normalizar este texto automaticamente."""
    
    try:
        font = ImageFont.load_default()
    except:
        font = None
    
    # Desenha o texto
    draw.multiline_text((50, 30), texto, fill='black', font=font, spacing=5)
    
    # Salva a imagem
    image_path = 'demo_documento.png'
    image.save(image_path)
    print(f"✓ Imagem demo criada: {image_path}")
    
    return image_path


def demo_preprocessamento():
    """Demonstra o pré-processamento de imagem."""
    print("\n=== DEMO: Pré-processamento de Imagem ===")
    
    # Cria imagem demo
    image_path = criar_imagem_demo()
    
    # Inicializa o processador
    processor = ImagePreprocessor()
    
    # Processa a imagem
    print("🔄 Processando imagem...")
    processed_image = processor.preprocess_for_ocr(
        image_path,
        target_height=600,
        enhance_contrast_factor=1.5,
        binarization_method='otsu'
    )
    
    # Salva resultado
    processor.save_processed_image('demo_processada.png')
    print("✓ Imagem processada salva como: demo_processada.png")
    
    return "Texto extraído simulado: Este é um documento de exemplo para OCR..."


def demo_pos_processamento():
    """Demonstra o pós-processamento de texto."""
    print("\n=== DEMO: Pós-processamento de Texto ===")
    
    # Texto simulado com erros típicos de OCR
    texto_ocr_simulado = """ESte e um d0cument0 de exempl0 para 0CR.
    
C0ntem inf0rmaç0es c0m0:
- Emall: exempl0@emall.c0m  
- Telef0ne: (11) 99999-9999
- Numer0s: 123.45 e 67.89
- Data: 24/10/2025

0 sistema p0de extrair e n0rmalizar este text0 aut0maticamente."""
    
    print("📝 Texto original (com erros simulados de OCR):")
    print("-" * 50)
    print(texto_ocr_simulado)
    print("-" * 50)
    
    # Inicializa o pós-processador
    processor = TextPostProcessor()
    
    # Processa o texto
    print("\n🔄 Aplicando pós-processamento...")
    result = processor.process_text_complete(
        texto_ocr_simulado,
        remove_accents=False,
        normalize_case_method='sentence'
    )
    
    print("\n✅ Texto após pós-processamento:")
    print("-" * 50)
    print(result['processed_text'])
    print("-" * 50)
    
    # Mostra informações extraídas
    info = result['extracted_info']
    print("\n📊 Informações extraídas automaticamente:")
    if info['emails']:
        print(f"📧 Emails: {info['emails']}")
    if info['phone_numbers']:
        print(f"📞 Telefones: {info['phone_numbers']}")
    if info['numbers']:
        print(f"🔢 Números: {info['numbers']}")
    
    # Mostra métricas
    metrics = result['metrics']
    print(f"\n📈 Métricas do texto:")
    print(f"   • Palavras: {metrics['word_count']}")
    print(f"   • Sentenças: {metrics['sentence_count']}")
    print(f"   • Tamanho médio de palavra: {metrics['avg_word_length']}")
    
    return result


def main():
    """Executa a demonstração completa."""
    print("🎯 DEMONSTRAÇÃO DO SISTEMA OCR")
    print("=" * 60)
    print("⚠️  MODO DEMO (sem Tesseract)")
    print("   Demonstra pré e pós-processamento com dados simulados")
    print("=" * 60)
    
    try:
        # Demo pré-processamento
        demo_preprocessamento()
        
        # Demo pós-processamento  
        result = demo_pos_processamento()
        
        print(f"\n🎉 DEMONSTRAÇÃO CONCLUÍDA!")
        print("✅ O sistema está funcionando corretamente")
        print("💡 Após instalar o Tesseract, você poderá processar imagens reais")
        
        # Salva resultado demo
        with open('demo_resultado.txt', 'w', encoding='utf-8') as f:
            f.write(result['processed_text'])
        print("💾 Resultado salvo em: demo_resultado.txt")
        
    except Exception as e:
        print(f"❌ Erro na demonstração: {e}")


if __name__ == "__main__":
    main()