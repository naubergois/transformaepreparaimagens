# Transformador de Imagens Inteligente (Gemini 16:9)

Este projeto usa a IA do Google (Gemini 1.5 Flash) para **entender suas imagens**, encontrar o sujeito principal e recortar automaticamente para o formato 16:9 sem perder a parte importante.

## Configuração

1.  **Obtenha sua Chave de API**:
    *   Acesse o [Google AI Studio](https://aistudio.google.com/).
    *   Crie uma API Key.
2.  **Configure o arquivo `.env`**:
    *   Abra o arquivo `.env` neste diretório.
    *   Substitua `sua_chave_aqui` pela sua chave real.
    *   Exemplo: `GEMINI_API_KEY=AIzaSyD...`

## Como Usar

1.  Coloque suas imagens (.jpg, .png, etc) na pasta `imagens`.
2.  Instale as dependências:
    ```bash
    pip install -r requirements.txt
    ```
3.  Execute o script inteligente:
    ```bash
    python transform_smart.py
    ```

## O que é "Nano Banana"?
O script utiliza o modelo **Gemini 1.5 Flash**, que é a versão mais rápida e eficiente (similar ao conceito de "Nano") disponível na API atualmente. Ele analisa a imagem e diz ao Python exatamente onde cortar para garantir o melhor enquadramento.
