# PROJECT.md

Esta documentação foi criada exclusivamente a partir do código, arquivos de configuração e testes presentes no repositório. Não há README principal no projeto; a estrutura e os comportamentos abaixo foram inferidos a partir dos módulos Python, Makefile, Pipfile, Dockerfile, scripts e testes.

## 1. Propósito do projeto

O repositório implementa um scraper de novelas em Python que:

- baixa páginas de séries/novelas a partir de uma URL;
- descobre a lista de capítulos, seja pela tabela de conteúdo da página ou por "next chapter" links;
- extrai o conteúdo de cada capítulo em Markdown;
- salva os capítulos e um manifest JSON em `data/`;
- monta um EPUB com os capítulos coletados.

O arquivo `src/scraper/cli.py` descreve a funcionalidade principal como "Scrape a whole novel and build an EPUB." ("raspar uma novela inteira e construir um EPUB"). O módulo `src/ebook/builder.py` confirma o comportamento final: um EPUB multi-capítulo gerado a partir de um `Manifest`.

## 2. Visão geral da arquitetura

O projeto está organizado em três áreas principais:

- `src/scraper/`: scraping, descoberta de capítulos, adaptação por site, persistência, modelos e CLI.
- `src/ebook/`: geração de EPUB.
- `src/utils/`: utilidades compartilhadas, especialmente logging.

A lógica principal está no fluxo:

1. `NovelScraper.scrape_novel()` escolhe um adapter para a URL.
2. `discover_chapters()` tenta coletar os capítulos por tabela de conteúdo.
3. Se não houver TOC, cai para uma varredura por links "next chapter".
4. Cada capítulo é baixado e salvo na estrutura de `data/`.
5. `build_epub()` lê o manifest e as páginas em Markdown para criar o arquivo `.epub`.

## 3. Estrutura de diretórios

```text
.
├── AGENTS.md
├── CLAUDE.md
├── Dockerfile
├── Makefile
├── Pipfile
├── requirements.txt
├── docker-compose.yml
├── scripts/
│   └── scrape_and_build.sh
├── src/
│   ├── ebook/
│   │   ├── __init__.py
│   │   ├── builder.py
│   │   └── generator.py
│   ├── scraper/
│   │   ├── adapters/
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── centralnovel.py
│   │   │   ├── generic.py
│   │   │   └── registry.py
│   │   ├── __init__.py
│   │   ├── cli.py
│   │   ├── crawler.py
│   │   ├── discovery.py
│   │   ├── fetch.py
│   │   ├── html2md.py
│   │   ├── models.py
│   │   ├── novel_scraper.py
│   │   ├── storage.py
│   │   └── text.py
│   └── utils/
│       ├── __init__.py
│       └── logger.py
├── tests/
│   ├── conftest.py
│   ├── fixtures/
│   │   ├── centralnovel_chapter.html
│   │   └── centralnovel_series.html
│   ├── integration/
│   └── unit/
│       ├── test_centralnovel_adapter.py
│       ├── test_discovery.py
│       ├── test_ebook_builder.py
│       ├── test_registry_and_text.py
│       └── test_storage.py
├── data/
│   └── dual_cultivation___cap_tulo_215.md
└── .pytest_cache/
```

## 4. Dependências e tecnologias

### Dependências do projeto

`Pipfile` e `requirements.txt` registram as seguintes dependências:

```text
requests
beautifulsoup4
lxml
ebooklib
markdown
pytest
pytest-mock
pytest-cov
ruff
isort
black
```

`Pipfile` também fixa a versão do Python do ambiente para `3.11`:

```toml
[requires]
python_version = "3.11"
```

### Função de cada dependência observada no código

- `requests`: usado em `Fetcher` e `crawler.py` para baixar páginas HTTP.
- `beautifulsoup4` + `lxml`: usadas para analisar HTML e extrair conteúdo.
- `ebooklib`: usada para escrever EPUBs em `src/ebook/builder.py` e `src/ebook/generator.py`.
- `markdown`: usado para transformar Markdown em HTML antes de empacotar o EPUB.
- `pytest`, `pytest-mock`, `pytest-cov`: usados para testes e cobertura.
- `ruff`, `isort`, `black`: usados para lint/format.

## 5. Instalação e configuração

### Instalação local

O `Makefile` define a instalação via Pipenv:

```bash
make install
```

Comando efetivo declarado no Makefile:

```bash
rtk pipenv install --dev
```

### Dependências de execução em Docker

`Dockerfile` usa Python 3.11 slim:

```dockerfile
FROM python:3.11-slim AS builder
```

Além disso, define:

```dockerfile
ENV PYTHONPATH=/app/src
```

e instala o conjunto das dependências listadas em `requirements.txt`:

```bash
pip install --no-cache-dir -r requirements.txt
```

### Docker Compose

`docker-compose.yml` monta o projeto em `/app` e executa:

```yaml
command: make -n
```

Ou seja, o serviço em Docker não executa scraping por padrão; apenas mostra a saída de `make -n`.

## 6. Configuração relevante observada no código

### `PYTHONPATH`

O projeto depende de `src` no `PYTHONPATH` para importar pacotes como `scraper` e `ebook`.

Exemplos observados:

```bash
PYTHONPATH=src ./scripts/scrape_and_build.sh "${URL}" "${OUTPUT}"
PYTHONPATH=src python -m scraper.cli "${URL}" ...
```

### `data/` como diretório de trabalho

O projeto usa `data` como diretório padrão para armazenar capítulos e manifestos de novelas. O `Storage` cria estruturas do tipo:

```text
data/<novel-slug>/
  manifest.json
  chapters/
    0001_titulo_capitulo.md
```

## 7. Comandos disponíveis

### Makefile

O `Makefile` define os alvos:

```make
.PHONY: install lint format test scrape novel clean
```

#### `make install`

Instala dependências em ambiente Pipenv:

```bash
rtk pipenv install --dev
```

#### `make lint`

Executa `ruff` e `isort` em modo de checagem:

```bash
rtk ruff src/ tests/
rtk isort --check-only src/ tests/
```

#### `make format`

Formata código com `isort` e `black`:

```bash
rtk isort src/ tests/
rtk black src/ tests/
```

#### `make test`

Executa a suíte de testes:

```bash
rtk python -m pytest -v tests/
```

#### `make scrape`

Uso documentado no Makefile:

```bash
make scrape URL=<page_url> OUTPUT=output/book.epub
```

A execução chama:

```bash
PYTHONPATH=src ./scripts/scrape_and_build.sh "${URL}" "${OUTPUT}"
```

Observação: nesta implementação o script de wrapper gera Markdown e não executa o EPUB no passo final; a chamada ao gerador de EPUB está comentada.

#### `make novel`

Uso documentado no Makefile:

```bash
make novel URL=<series_url> [OUTPUT=book.epub] [DELAY=1.0] [MAX=5000]
```

Executa:

```bash
PYTHONPATH=src python -m scraper.cli "${URL}" \
    $(if ${OUTPUT},--output "${OUTPUT}") \
    $(if ${DELAY},--delay ${DELAY}) \
    $(if ${MAX},--max-chapters ${MAX})
```

#### `make clean`

Remove o ambiente virtual:

```bash
rtk rm -rf .venv
```

### CLI do scraper

`src/scraper/cli.py` define esta interface:

```bash
python -m scraper.cli <series_url> [--output book.epub]
    [--delay 1.0] [--max-chapters 5000] [--no-resume]
    [--no-epub] [--data-dir data]
```

Opções observadas:

- `url`: URL da série/índice do romance.
- `-o, --output`: caminho do EPUB gerado.
- `--delay`: tempo em segundos entre requisições.
- `--max-chapters`: limite de segurança do número de capítulos.
- `--data-dir`: diretório de escrita para capítulos e manifest.
- `--no-resume`: rebaixa capítulos mesmo que já existam em disco.
- `--no-epub`: apenas raspa, sem construir EPUB.
- `--no-robots`: ignora `robots.txt` (consumidor responsável).

### CLI de crawler simples

`src/scraper/crawler.py` implementa:

```bash
python -m scraper.crawler <url>
```

A função `main()` exige exatamente um argumento e imprime Markdown para stdout.

### CLI do gerador de EPUB simples

`src/ebook/generator.py` implementa:

```bash
python -m ebook.generator <input.md> <output.epub>
```

Este módulo é um gerador mais simples: lê um arquivo Markdown e cria um EPUB com um único capítulo.

## 8. Fluxo principal de execução

### 8.1 Fetching e politeness

`src/scraper/fetch.py` centraliza toda a rede. A classe `Fetcher` inclui:

- `delay` por host;
- jitter aleatório de até 50% do delay;
- `max_retries` com backoff exponencial;
- `respect_robots` para consultar `robots.txt`;
- timeout por requisição.

Se o host bloqueia acesso via `robots.txt`, `Fetcher.fetch()` levanta `FetchError`.

### 8.2 Descoberta de capítulos

`src/scraper/discovery.py` tenta duas abordagens:

1. `TOC` (table of contents): extrai a lista de capítulos do index da série.
2. fallback: percorre links de "next chapter".

A lista é deduplicada por URL e limitada por `max_chapters`.

### 8.3 Adapters por site

O sistema usa adapters: `src/scraper/adapters/base.py` define o contrato de um adapter específico.

Adapters registrados:

- `CentralNovelAdapter` para `centralnovel.com`
- `GenericAdapter` como fallback quando o domínio não é conhecido

O `registry.py` usa `find_adapter(url)` para selecionar o adapter mais específico disponível.

#### Exemplos de seletors usados no adapter CentralNovel

Abaixo, um resumo do que o código identifica:

- lista de capítulos: `li.wp-manga-chapter a`
- próximo capítulo: `.next_page`, `a[rel='next']`, `.nav-next a`, `.next-chapter`
- conteúdo: `.reading-content`, `.text-left`, `.entry-content`, `.chapter-content`
- título do livro: `.post-title h1`
- capa: `.summary_image img`
- sinopse: `.summary__content` ou `.summary_content`
- autor: `.author-content a`

## 9. Modelos de dados

Os dataclasses em `src/scraper/models.py` resumem o domínio do projeto:

- `Page`: URL + HTML bruto
- `ChapterRef`: referência a capítulo antes do download
- `Chapter`: capítulo já convertido para Markdown
- `NovelInfo`: título, autor, capa, sinopse, URL de origem e slug
- `Manifest`: contém `NovelInfo` + lista de capítulos
- `Ebook`: contêiner legado para compatibilidade

## 10. Persistência em disco

A classe `Storage` em `src/scraper/storage.py` salva os dados do projeto em `data/`.

### Estrutura típica

```text
data/
  dual_cultivation/
    manifest.json
    chapters/
      0001_capitulo_1.md
      0002_capitulo_2.md
```

### Regras observadas

- cada capítulo é salvo em um arquivo Markdown com cabeçalho `# Título`;
- o nome do arquivo usa o índice e um slug derivado do título;
- o `manifest.json` mantém a fonte de verdade de tudo que foi raspado.

### Reuso e retomada

`NovelScraper._scrape_chapters()` verifica se um capítulo já existe antes de rebaixar:

```python
if resume and self.storage.has_chapter(novel, ref.index, ref.title or "chapter"):
```

Esse comportamento habilita retomada de execução interrompida.

## 11. Geração de EPUB

A montagem do EPUB acontece em `src/ebook/builder.py`.

### O que o `build_epub` faz

- cria um `epub.EpubBook()`;
- define `identifier`, título, idioma (`pt-br`) e autor;
- adiciona capa quando `cover_url` existe;
- transforma cada capítulo em XHTML;
- adiciona elementos `nav`/`toc` ao livro;
- escreve o `.epub` final com `epub.write_epub()`.

### Observação importante

O script `scripts/scrape_and_build.sh` tem o passo de geração comentado:

```bash
# python -m ebook.generator "data/${slug}.md" "$OUTPUT"
```

Em outros termos, o wrapper de shell atual gera Markdown em `data/`, mas a serialização final para EPUB está parcialmente comentada no código do repositório observado.

## 12. Conversão HTML para Markdown

`src/scraper/html2md.py` contém a lógica de extração textual: os blocos principais são convertidos em Markdown sem depender de bibliotecas externas. As regras incluem:

- remoção de `script`, `style`, `noscript`, `iframe`, `form`, `button`;
- remoção de containers com classes contendo `ads`, `advert`, `sharedaddy` ou `code-block`;
- `p` vira parágrafos em Markdown;
- `h1` a `h4` viram headings Markdown;
- `img` vira `![](...)` com URL absoluta;
- deduplicação de trechos repetidos.

## 13. Utilitários de texto

`src/scraper/text.py` oferece `slugify()`, que:

- remove acentos;
- converte letras para minúsculas;
- substitui caracteres não alfanuméricos por underscore;
- reduz múltiplos underscores;
- retorna `novel` quando o texto fica vazio.

Exemplos de teste observados:

```python
slugify("Dual Cultivation – Capítulo 215")
# -> "dual_cultivation_capitulo_215"
```

## 14. Exemplos de uso

### Exemplo 1: scraping completo de uma série

```bash
PYTHONPATH=src python -m scraper.cli "https://centralnovel.com/series/devourer/" \
  --output data/devourer.epub --delay 1.0 --max-chapters 5000
```

Esse comando usa:

- `CentralNovelAdapter` para o domínio `centralnovel.com`;
- `NovelScraper` para coletar capítulos;
- `build_epub()` para gerar o arquivo final.

### Exemplo 2: só baixar o conteúdo bruto em Markdown

```bash
PYTHONPATH=src python -m scraper.crawler "https://example.com/novel/page"
```

Este comando imprime um Markdown simples da página para stdout, contendo título + parágrafos.

### Exemplo 3: converter um arquivo Markdown em EPUB

```bash
PYTHONPATH=src python -m ebook.generator data/dual_cultivation___cap_tulo_215.md output/book.epub
```

Esse modo cria um EPUB simples com um único capítulo inicial.

### Exemplo 4: uso via Makefile

```bash
make novel URL=https://centralnovel.com/series/devourer/ OUTPUT=book.epub DELAY=1.0 MAX=5000
```

## 15. Testes e validação

A suíte foi escrita em `tests/` e cobre:

- adapter para CentralNovel;
- descoberta por TOC e fallback por next-link;
- persistência em `Storage`;
- geração de EPUB;
- registro de adapters;
- utilitário `slugify`.

Comandos esperados por `Makefile`:

```bash
make test
```

ou diretamente:

```bash
PYTHONPATH=src python -m pytest -v tests/
```

## 16. Observações concretas do código

- O projeto não inclui README detalhado nem documentação de instalação fora dos arquivos de configuração;
- a prática de scraping respeita `robots.txt` por padrão em `Fetcher`;
- a execução poderia ser interrompida e retomada a partir de capítulos já salvos em disco;
- a coleta é feita por site/adapter, com fallback genérico para URLs desconhecidas;
- o projeto está fortemente orientado a arquivos locais em `data/` em vez de banco de dados;
- a parte de geração de EPUB está implementada de forma concreta e a parte de shell wrapper ainda representa um fluxo parcialmente comentado.

## 17. Conclusão

O projeto é um web scraper de novelas que converte páginas de série/capítulo em Markdown e, em seguida, montam um arquivo EPUB. Ele é estruturado em módulos de scraping (`scraper`), embalagem de ebooks (`ebook`) e utilitários (`utils`), com suporte a adapters por domínio, persistência local, uso de `robots.txt`, e execução por CLI ou Makefile.
