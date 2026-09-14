# Decisões Arquiteturais (web-scrapling)

## 1. Linguagem de implementação
- **Python 3.11+**
  *Rationale*: ampla adoção em scraping, rica biblioteca de parsing e geração de e‑book, facilidade de escrita de testes unitários e CI.

## 2. Estrutura de pastas
- `src/` – código fonte organizado por domínio (scraper, ebook, utils).
- `tests/` – unitários e integração; subpastas `unit/`, `integration/`.
- `scripts/` – wrappers de pipeline; todos os scripts são declarados como `bash`.
- `docs/` – documentação técnica (arquitetura, guias de uso).

## 3. Dependências
| Domain | Libraries | Notes |
|--------|-----------|-------|
| **Scraping** | `requests`, `beautifulsoup4`, `lxml` | HTTP + parsing |
| **E‑book** | `ebooklib`, `markdown`, `pdfkit` | EPUB + PDF fallback |
| **Testes** | `pytest`, `pytest-mock`, `pytest-cov` | Cobertura 80% |
| **Lint** | `ruff`, `isort` | Formatting & static checks |
| **Dev** | `black`, `pipenv` | Desenvolvimento e empacotamento |

## 4. Estrutura de agendamento
- **Pipeline principal**: `scripts/scrape_and_build.sh`.
- **Makefile** define alvos: `install`, `lint`, `test`, `scrape`, `clean`.
- **CI** (GitHub Actions):
  ```yaml
  ci.yml
  ├─ lint → test → build → publish
  ```

## 5. Geração de e‑book
- **Formato**: EPUB (leve, compatível Kindle, iBooks).
- **Pipeline**:
  1. **Scraper** salva capítulos como Markdown (`data/*.md`).
  2. **Generator** empacota Markdown → EPUB usando `ebooklib`.
  3. Opcional: gera PDF via `wkhtmltopdf` (`pdfkit`).

## 6. Considerações de design
- **Modularidade**: cada camada (scraper, modelo, gerador) é testável separadamente.
- **Re‑utilização**: modelos de dados em `scraper/models.py` usados em testes e geração.
- **Escalabilidade**: `asyncio` opcional; futuros migrações para `httpx` + `parsel` se necessário.

## 7. Segurança e boas práticas
- **Credenciais**: não armazenadas no repo; use `.env` protegido.
- **Robots.txt**: respeitar ao implementar crawler.
- **Logging**: `utils.logger` centralizado; nível `INFO` por padrão.

## 8. Agents (futuro)
| Nome | Responsabilidade | Interface |
|------|------------------|-----------|
| `crawler-agent` | Recebe URL, retorna JSON estruturado | CLI via `click` |
| `generator-agent` | Recebe JSON, retorna arquivo EPUB | CLI via `click` |
| `pipeline-agent` | Coordena `crawler-agent` e `generator-agent`; publica artefato | CLI via `click` |

Cada agente será um script Python com CLI; será chamado via `rtk proxy python path/to/agent.py`.

## 9. Docstrings e Testes
- **Docstrings**: formato Google (params, returns).
- **Testes**: cobertura mínima 80%; relatórios de cobertura em `coverage.xml`.

## 10. Próximos passos
1. Inicializar repositório Git.
2. Criar Pipenv (`pipenv --python 3.11`).
3. Instalar dependências (`rtk pipenv install --dev`).
4. Criar esqueleto dos módulos (`src/scraper/__init__.py`, etc.).
5. Escrever testes iniciais (`tests/unit/`).
6. Configurar CI (`.github/workflows/ci.yml`).
7. Implementar `scripts/scrape_and_build.sh`.
8. Rastrear progresso nos issues do GitHub.

---
> Este documento serve como referência de arquitetura e deve ser revisado e atualizado conforme o projeto evolui.
