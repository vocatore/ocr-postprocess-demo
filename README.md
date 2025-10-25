# OCR Postprocess Demo

Um projeto completo de OCR (Optical Character Recognition) com pré-processamento de imagem e pós-processamento de texto em Python.

## 🎯 Funcionalidades

- **Pré-processamento de Imagem**: Melhora a qualidade da imagem para OCR
  - Redimensionamento inteligente
  - Conversão para escala de cinza
  - Melhoria de contraste
  - Remoção de ruído
  - Binarização (Otsu, adaptiva, threshold)
  - Correção de inclinação
  - Operações morfológicas

- **Extração de Texto (OCR)**: Usando Tesseract
  - Suporte a múltiplos idiomas
  - Extração com métricas de confiança
  - Detecção de caixas delimitadoras
  - Configurações personalizáveis

- **Pós-processamento de Texto**: Normalização e limpeza
  - Correção de erros comuns de OCR
  - Normalização de espaços e quebras de linha
  - Remoção de acentos (opcional)
  - Normalização de maiúsculas/minúsculas
  - Extração de informações (números, emails, telefones)
  - Métricas de qualidade do texto

## 📁 Estrutura do Projeto

```
ocr_postprocess_demo/
├── src/
│   ├── image_preprocessor.py    # Pré-processamento de imagens
│   ├── ocr_extractor.py         # Extração de texto via OCR
│   └── text_postprocessor.py    # Pós-processamento de texto
├── examples/                    # Imagens de exemplo
├── tests/                       # Testes unitários
├── main.py                      # Script principal
├── requirements.txt             # Dependências
└── README.md                    # Esta documentação
```

## 🚀 Instalação

### Pré-requisitos

1. **Python 3.8+**
2. **Tesseract OCR**
   - Windows: Baixe de https://github.com/UB-Mannheim/tesseract/wiki
   - macOS: `brew install tesseract`
   - Ubuntu: `sudo apt install tesseract-ocr`

### Configuração do Ambiente

1. Clone ou baixe o projeto:
```bash
git clone <url-do-repositorio>
cd ocr_postprocess_demo
```

2. Crie e ative um ambiente virtual:
```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

### Configuração do Tesseract (Opcional)

Se o Tesseract não estiver no PATH do sistema, você pode especificar o caminho:

```python
# No código ou via linha de comando
--tesseract-path "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

## 💻 Como Usar

### Uso Básico via Linha de Comando

```bash
# Processar uma imagem simples
python main.py imagem.jpg

# Especificar idioma (português é padrão)
python main.py imagem.jpg --language eng

# Especificar diretório de saída
python main.py imagem.jpg --output ./resultados

# Modo verboso
python main.py imagem.jpg --verbose

# Mostrar comparação de imagens
python main.py imagem.jpg --show-images
```

### Uso Programático

```python
from src.image_preprocessor import ImagePreprocessor
from src.ocr_extractor import OCRExtractor
from src.text_postprocessor import TextPostProcessor

# Inicializar módulos
image_processor = ImagePreprocessor()
ocr_extractor = OCRExtractor()
text_processor = TextPostProcessor()

# Pipeline completo
# 1. Pré-processar imagem
processed_image = image_processor.preprocess_for_ocr('imagem.jpg')

# 2. Extrair texto
ocr_result = ocr_extractor.extract_text_with_confidence(processed_image)

# 3. Pós-processar texto
final_result = text_processor.process_text_complete(ocr_result['text'])

print(final_result['processed_text'])
```

## 🔧 Configurações Avançadas

### Pré-processamento de Imagem

```python
# Configurações personalizadas
processed_image = image_processor.preprocess_for_ocr(
    'imagem.jpg',
    target_height=1000,              # Altura alvo
    enhance_contrast_factor=2.0,     # Fator de contraste
    denoise=True,                    # Remover ruído
    binarization_method='adaptive',   # Método de binarização
    correct_skew_enabled=True,       # Corrigir inclinação
    morphological_op='opening'       # Operação morfológica
)
```

### Extração OCR

```python
# Extração com múltiplos idiomas
result = ocr_extractor.extract_text_multiple_languages(
    image, 
    languages=['por', 'eng', 'spa']
)

# Extração apenas de números
numbers = ocr_extractor.extract_numbers_only(image)

# Extração com caixas delimitadoras
boxes = ocr_extractor.extract_text_with_boxes(image)
```

### Pós-processamento de Texto

```python
# Configurações personalizadas
result = text_processor.process_text_complete(
    text,
    remove_accents=False,            # Manter acentos
    normalize_case_method='title',   # Capitalizar palavras
    fix_line_breaks=True            # Corrigir quebras de linha
)
```

## 📊 Resultados e Relatórios

O sistema gera automaticamente:

1. **Imagem processada**: `processed_[nome].png`
2. **Texto limpo**: `[nome]_text.txt`
3. **Relatório completo**: `[nome]_report.json`

### Exemplo de Relatório JSON

```json
{
  "input_image": "documento.jpg",
  "processed_image": "processed_documento.png",
  "language": "por",
  "ocr_extraction": {
    "text": "Texto extraído...",
    "average_confidence": 87.5,
    "word_count": 245
  },
  "text_processing": {
    "processed_text": "Texto normalizado...",
    "metrics": {
      "word_count": 240,
      "sentence_count": 12,
      "avg_word_length": 5.2
    },
    "extracted_info": {
      "numbers": ["123", "45.67"],
      "emails": ["email@exemplo.com"],
      "phone_numbers": ["(11) 99999-9999"]
    }
  }
}
```

## 🧪 Exemplos de Uso

### 1. Documento de Texto Simples

```bash
python main.py documento.jpg --language por
```

### 2. Documento em Inglês

```bash
python main.py document.png --language eng
```

### 3. Imagem com Baixa Qualidade

Para imagens com baixa qualidade, o pré-processamento automático deve melhorar os resultados significativamente.

### 4. Extração de Dados Específicos

O sistema automaticamente extrai:
- Números e valores
- Endereços de email
- Números de telefone brasileiros
- Datas em formato DD/MM/AAAA

## 🔍 Solução de Problemas

### Erro: "Tesseract not found"

1. Verifique se o Tesseract está instalado
2. Adicione o Tesseract ao PATH do sistema
3. Use o parâmetro `--tesseract-path` para especificar o caminho

### Baixa Precisão do OCR

1. Verifique a qualidade da imagem original
2. Experimente diferentes métodos de binarização
3. Ajuste os parâmetros de pré-processamento
4. Verifique se o idioma está correto

### Problemas com Caracteres Especiais

1. Certifique-se de que o arquivo está sendo salvo em UTF-8
2. Verifique se o idioma do Tesseract suporta os caracteres
3. Use o pós-processamento para corrigir caracteres mal interpretados

## 📚 Dependências

- `opencv-python`: Processamento de imagens
- `pillow`: Manipulação de imagens
- `pytesseract`: Interface Python para Tesseract
- `numpy`: Operações numéricas
- `matplotlib`: Visualização (opcional)
- `scikit-image`: Algoritmos de processamento de imagem
- `nltk`: Processamento de linguagem natural
- `unidecode`: Remoção de acentos
- `regex`: Expressões regulares avançadas

## 🤝 Contribuindo

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/nova-feature`)
3. Commit suas mudanças (`git commit -am 'Adiciona nova feature'`)
4. Push para a branch (`git push origin feature/nova-feature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 🆘 Suporte

Se você encontrar problemas ou tiver dúvidas:

1. Verifique a seção de solução de problemas acima
2. Consulte a documentação do Tesseract
3. Abra uma issue no repositório do projeto

## 🏆 Recursos Futuros

- [ ] Interface gráfica (GUI)
- [ ] Suporte a processamento em lote
- [ ] Integração com APIs de OCR na nuvem
- [ ] Treinamento de modelos customizados
- [ ] Suporte a documentos PDF
- [ ] API REST para integração
- [ ] Docker container
- [ ] Otimizações de performance

---

**Desenvolvido com ❤️ para facilitar a extração e processamento de texto de imagens.**