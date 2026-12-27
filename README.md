# Histórias do Velho Nazim

[Edição ilustrada no GitHub Pages](https://florencioq.github.io/historias-nazin/)

O acervo reúne os 29 capítulos do manuscrito, incluindo a introdução e os fragmentos de “O Ladrão” e “A Fome”. As ilustrações foram geradas com IA a partir das cenas descritas nos relatos. O retrato da capa foi inspirado em uma fotografia de Nazim.

Cada ilustração abre o vídeo correspondente do canal [Histórias do Nazim](https://www.youtube.com/@Nazim-BR/videos). O reprodutor só é carregado ao clicar em **Assistir ao vídeo**. O link **Abrir no YouTube** também funciona sem JavaScript ou ao abrir o HTML diretamente do computador.

## Manutenção

- O arquivo original é `Histórias do Nazin.md`. A grafia no título da edição é **Nazim**.
- Depois de alterar o texto, execute `python gerar.py` com Python 3.9 ou superior. O gerador usa apenas a biblioteca padrão. Se mudar o título de um capítulo, retire o HTML antigo após verificar o novo endereço.
- Para adicionar capítulos, mantenha a numeração do manuscrito, atualize as descrições em `ART` e inclua a ilustração WebP numerada em `docs/assets/` e a miniatura em `docs/assets/mini/`.
- Atualize `VIDEOS` em `gerar.py` com o identificador e a duração da gravação de cada capítulo.
- Para testar no computador, execute `python -m http.server 8000 --directory docs` e abra [a página local](http://localhost:8000/).
- A publicação usa a pasta `docs` da branch `master`. Inclua as páginas geradas e o índice de busca no commit.

O site usa HTML, CSS e JavaScript estáticos. A leitura e a navegação entre os capítulos funcionam sem JavaScript. Busca, visualização em lista, marcadores e tamanho de letra são recursos do navegador. As preferências ficam no armazenamento local do leitor.

As fontes Fraunces, DM Sans e Source Serif 4 são servidas localmente. As respectivas licenças acompanham os arquivos em `docs/fontes`.
