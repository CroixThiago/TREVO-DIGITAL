# Trevo Digital — Estudo Prático de Vibe Coding

> **AVISO IMPORTANTE — PROJETO DE ESTUDO DE VIBE CODING**
>
> Este repositório documenta **um estudo prático de Vibe Coding** (desenvolvimento guiado iterativamente por intenção, revisão visual e prompts em linguagem natural com assistência de IA).
> Todo o código-fonte, a modelagem normalizada em 4ª Forma Normal (4FN), as APIs REST, os front-ends Web/Mobile e a documentação vetorial foram explorados e refinados por **Vibe Coding** a partir das telas visuais originais em [`assets/`](assets/) e do case conceitual original *Design Challenge 20201215 — Trevo Digital*.
> Trata-se exclusivamente de um **laboratório de estudo e prototipação via Vibe Coding**, não devendo ser utilizado diretamente como sistema comercial/financeiro em produção sem auditoria e endurecimento dedicados.

---

## O que este estudo de Vibe Coding explora

Partindo das telas conceituais criadas para o e-commerce sustentável **TrevoDigital** (incluindo o mascote/assistente virtual em [`assets/cONVERSA COM O ROBO.png`](assets/cONVERSA%20COM%20O%20ROBO.png) e os fluxos de produto e checkout), este estudo de **Vibe Coding** investigou até onde é possível levar uma arquitetura completa **100% Python**, partindo da camada de dados:

1. **Arquitetura Orientada ao Dado (Data-First 4FN):**
   - [`data/schema/schema_4fn.sql`](data/schema/schema_4fn.sql) e [`data/schema/data_dictionary_4fn.json`](data/schema/data_dictionary_4fn.json) estruturam **71 tabelas normalizadas em 4ª Forma Normal**.
   - Persistência dupla intercambiável sem necessidade de SGBD externo: **JSON Local (`data/store.json`)** via `LocalJsonRepository` (padrão) ou **SQLite embarcado (`data/trevo_digital.db`)** com integridade referencial validada (`TREVO_STORAGE=json|sqlite`).
2. **Design System & Documentação sem Markdown adicional (SVG + PDF):**
   - Tokens oficiais em [`design-system/tokens/design-tokens.json`](design-system/tokens/design-tokens.json) e [`design-system/tokens/tokens.css`](design-system/tokens/tokens.css).
   - **17 pranchas vetoriais em SVG** e **dossiês em PDF** em [`design-system/svg/`](design-system/svg/) e [`design-system/pdf/`](design-system/pdf/), cobrindo Design System, UML (Casos de Uso, Classes, Sequência, Acesso), MER/DER 4FN, Contrato de APIs, Personas/RBAC e Acessibilidade AAA.
3. **Acessibilidade WCAG 2.2 Nível AAA & Modo Claro / Modo Escuro:**
   - Contraste auditado matematicamente (`>= 7.0:1` em texto normal/ações e `>= 3.0:1` em bordas), alvos táteis `>= 44px`, anéis `:focus-visible` de `3px` e alternância dinâmica entre `[data-color-mode="light"]` e `[data-color-mode="dark"]`.
4. **Personas, Níveis de Acesso (L0–L5) & Painel Administrativo:**
   - Perfis `VISITANTE` (`L0`), `CLIENTE` (`L1`), `VENDEDOR` (`L2`), `VENDEDOR_OURO` (`L3`), `SUPORTE_AUDITORIA` (`L4`, somente leitura) e `ADMIN` (`L5`, controle total com 17 permissões RBAC), além do ator de serviço isolado `TREVOBOT` e trilha de auditoria em `auditoria_acesso`.
5. **Back-end FastAPI + Front-end Web Desktop SSR + App Mobile Kivy:**
   - **APIs REST (`/api/v1/*`)** documentadas via OpenAPI (`/docs` e `/redoc`).
   - **Web Desktop (`web_desktop/`)** em FastAPI + Jinja2 com vitrine paginada, SEO (`JSON-LD`), modal de avaliação, checkout em 6 etapas (voucher `TREVO35`, seguro, endereço, Cartão/PIX/Bitcoin com simulação de erro BTC), console `/admin` e **Assistente Digital TrevoBot flutuante** em todas as páginas via `POST /trevobot/ask`.
   - **Mobile Kivy (`mobile_kivy/`)** em Python + `.kv` puro (sem KivyMD), consumindo `ThemeManager` e `MobileController` com telas fiéis às ilustrações originais e modal interativo do **TrevoBot**.

---

## Como executar e testar o estudo de Vibe Coding

### 1. Preparar os dados locais (4FN) e rodar os testes
```powershell
cd C:\Users\Thiago\OneDrive\Documentos\PROJETOS\TREVO-DIGITAL
python scripts/bootstrap_dev.py
python -m unittest discover -s tests -v
```

### 2. Executar Web Desktop + APIs REST (`/docs`)
```powershell
uvicorn web_desktop.app:app --reload --port 8000
```
- Vitrine Claro AAA: `http://127.0.0.1:8000`
- Vitrine Escuro AAA: `http://127.0.0.1:8000/?mode=dark`
- Checkout (Voucher `TREVO35`, TrevoBot e meios de pagamento): `http://127.0.0.1:8000/checkout`
- Painel Administrativo (`L4`/`L5`): `http://127.0.0.1:8000/admin`
- Documentação Interativa da API: `http://127.0.0.1:8000/docs` e `http://127.0.0.1:8000/redoc`

### 3. Executar o App Mobile Kivy (`.kv`)
*(Caso ainda não possua o `kivy` instalado no ambiente Python:)*
```powershell
pip install kivy
python -m mobile_kivy.main
```

### Contas de Demonstração (Ambiente de Estudo Local)
| Nível | Perfil RBAC | E-mail | Senha |
| :--- | :--- | :--- | :--- |
| `L1` | `CLIENTE` (Biometria OK) | `jairo.msd@hotmail.com` | `trevo123` |
| `L3` | `VENDEDOR_OURO` | `contato@palmiervert.eco` | `palmier123` |
| `L4` | `SUPORTE_AUDITORIA` (Read-Only) | `marina.audit@trevodigital.com.br` | `audit123` |
| `L5` | `ADMIN` (Biometria OK) | `admin@trevodigital.com.br` | `admin#trevo` |

---

## Documentação Técnica (SVG e PDF)
Durante o estudo de **Vibe Coding**, toda a documentação complementar foi produzida em **SVG** e **PDF**:
- [`design-system/pdf/Trevo-Digital-Design-System-Documentacao-Completa.pdf`](design-system/pdf/Trevo-Digital-Design-System-Documentacao-Completa.pdf)
- [`design-system/pdf/Trevo-Digital-Modelagem-UML-Acesso-MER-DER-4FN.pdf`](design-system/pdf/Trevo-Digital-Modelagem-UML-Acesso-MER-DER-4FN.pdf)
- [`design-system/pdf/Trevo-Digital-Documentacao-APIs-REST.pdf`](design-system/pdf/Trevo-Digital-Documentacao-APIs-REST.pdf)
- [`design-system/pdf/Trevo-Digital-Arquitetura-Tecnica-Kivy-Web-JSON.pdf`](design-system/pdf/Trevo-Digital-Arquitetura-Tecnica-Kivy-Web-JSON.pdf)
- [`design-system/pdf/Trevo-Digital-Personas-Niveis-Acesso-e-Admin.pdf`](design-system/pdf/Trevo-Digital-Personas-Niveis-Acesso-e-Admin.pdf)
- [`design-system/pdf/Trevo-Digital-Acessibilidade-AAA-e-Modo-Escuro.pdf`](design-system/pdf/Trevo-Digital-Acessibilidade-AAA-e-Modo-Escuro.pdf)

---

## Origem do Case Base
- O escopo inicial deste estudo partiu do desafio conceitual *Design Challenge 20201215 — Trevo Digital* ([vídeo de apresentação original](https://youtu.be/dBKSROf01Lw)) e dos protótipos visuais criados na pasta [`assets/`](assets/), expandidos iterativamente neste experimento de **Vibe Coding**.
