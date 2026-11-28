# Backend: contexto para o Ricardo e o Rodrigo

> ## ⚠️ É hackathon: não temos tempo.
> A demo precisa rodar com **dados reais**: Postgres do Docker, nada de mock, e o **Devin fazendo o OCR** da foto do caderno.
> **Tirem os mocks já**, na ordem da seção 4. Cada rota que ainda devolve `mocks.py` é uma rota que não conta na demo.

## 1. O que já está na `main`

| Peça | Onde | De quem |
|---|---|---|
| Postgres no Docker (`docker compose up -d db`) | `docker-compose.yml`, `db/init/` | Rodrigo (#35) |
| `POST /entrar` real no banco | `routers/alunos.py`, `app/db.py` | Rodrigo (#35) |
| Motor de questões (SymPy) | `services/questoes/` | #23 |
| App com câmera abaixo das alternativas | `app/src/foto.tsx`, `app/src/api-foto.ts` | Mikael (#33) |
| **Foto da resolução + OCR com o Devin** | `routers/resolucao.py`, `services/ocr.py`, `db/init/04_resolucoes.sql` | Mikael (este PR) |

Ainda abertos: #25 (cliente Devin), #26 (Docker da API + web), #37 (`/questao` e `/responder` reais).

## 2. Rodar (Windows)

Instalar uma vez: Windows 10 22H2 ou 11 com virtualização ligada na BIOS, **WSL 2** (`wsl --install` no PowerShell como administrador, reinicie e rode `wsl --update`), **Docker Desktop** com WSL 2 (deixe aberto), **Git** e **Python 3.12**. Para o app, também **Node 20+**.

```powershell
docker compose up -d db                         # Postgres com o schema e a turma MAT10A
cd backend
py -3.12 -m venv .venv
.venv\Scripts\pip install -r requirements-dev.txt
copy .env.example .env                           # preencha DEVIN_API_KEY e DEVIN_ORG_ID
.venv\Scripts\uvicorn main:app --reload --host :: --port 8000
```

- API: http://localhost:8000/docs
- Mudou algo em `db/init`? `docker compose down -v` e `docker compose up -d db`. **Isso apaga o banco.**
- Testes: `.venv\Scripts\pytest -q`. Com o banco real: defina `TEST_DATABASE_URL=postgresql://hackia:hackia@localhost:5432/hackiabrasil`.
- Na primeira vez, o Firewall do Windows pergunta: **permita**, senão o celular não alcança a API.

**O banco não vai para o git.** No repositório fica só a *receita* (`db/init/*.sql`). Os dados ficam num volume do Docker em cada PC. Na demo, o PC de quem apresenta é o servidor.

## 3. Devin: o OCR da foto

**Como funciona:**
1. O app manda a foto em `POST /resolucao/foto`. A API grava, responde `processando` na hora e dispara a análise em segundo plano.
2. `services/ocr.py` sobe a foto (`POST /attachments`) e cria uma sessão v3 com `attachment_urls` e um JSON Schema obrigatório: passos lidos + primeiro erro numa das 3 lacunas.
3. Consulta a sessão a cada 5 s até sair o resultado, e encerra a sessão para não gastar ACU.
4. O app consulta `GET /resolucao/{id}` a cada 3 s e mostra os passos ✓/✗.

**Chave:** Devin → Configurações → Devin API → **Usuários de serviço** → *Provisionar usuário de serviço*.
- Escolha um papel que permita criar sessões (`UseDevinSessions`).
- O token começa com `cog_` e **aparece uma vez só**.
- A aba "Chaves de API (legado)" (`apk_`) **não** funciona com a API v3.

No `.env`: `DEVIN_API_KEY=cog_...` e `DEVIN_ORG_ID=org-...`. Sem eles, o OCR roda em modo mock.
Ajustes opcionais: `DEVIN_MODE=fast`, `DEVIN_MAX_ACU=2`, `OCR_TIMEOUT=300`, `OCR_INTERVALO=5`.

**🔴 Primeira coisa com a chave:**
```
cd backend
.venv\Scripts\python -m scripts.testar_devin scripts\minha-foto.jpg
```
Mostra o link da sessão, o tempo e o JSON. **A documentação do Devin não diz se ele lê imagens anexadas.** É o maior risco. Testem com uma foto real de caderno e avisem o Mikael do resultado.

**Não chamem o Devin esperando a resposta dentro de `/questao` ou `/responder`:** uma sessão leva minutos e a demo trava. Gerem antes e guardem no banco, ou disparem em segundo plano (como `routers/resolucao.py`).

**Integração com o #25:** o cliente do #25 ainda não tem anexo. Por isso a chamada com foto ficou em `services/ocr.py` (`_devin_com_foto`). Depois do #25 na `main`, movam essa função para o `DevinClient` (um parâmetro `anexos`).

## 4. Tirar os mocks: ordem

| # | Rota | O que falta | Hoje |
|---|---|---|---|
| ✅ #11 | `POST /entrar` | — | real |
| **#12/#13** | `POST /questao`, `POST /responder` | Gravar `questoes` e `respostas` no banco (PR #37). Gravar também o `analise_id` que o app manda. | mock (#37 aberto) |
| **#14** | `GET /turma/{id}/painel` | Contagens com SQL a partir de `respostas`. Alerta se a lacuna atingir `≥ ALERTA_LIMIAR`. | mock |
| foto | `/resolucao/*` | `_questao_para_ocr` usa a questão da demo; com o #37, buscar `a, b, c` pela `questao_id`. | real |
| app | `src/api.ts` | `EXPO_PUBLIC_USE_MOCK=false` quando `/questao`, `/responder` e `/painel` estiverem reais. | mock |

**⚠️ Gabarito:** no `backend/app/mocks.py` a alternativa correta é a **A**; no app (`src/api.ts`) é a **B**, com C = `sinal_menos_b`, A = `delta_sinal` e D = `divide_so_raiz`. Usem o app como referência ao gravar `questoes.alternativas`.

## 5. Pronto para a demo quando

- [ ] `docker compose up -d db` + API sobem no PC de quem apresenta
- [ ] `scripts.testar_devin` funciona com uma foto real
- [ ] `/questao`, `/responder` e `/painel` leem e gravam no Postgres (zero `mocks.py`)
- [ ] App com `EXPO_PUBLIC_USE_MOCK=false` faz o roteiro da Ana inteiro
- [ ] Foto da Ana mostra o passo errado vindo do Devin
- [ ] Painel mostra o alerta 22/38 calculado do banco

## 6. Celular

- **Wi-Fi do evento:** isola os aparelhos. Use o hotspot do celular ou `npm run start:tunnel`.
- **Hotspot 5G do iPhone:** pode ser **só IPv6**. A API sobe em `--host ::`. Na URL do app use colchetes: `EXPO_PUBLIC_API_URL=http://[2804:…]:8000`.
- **iPhone com Expo Go:** precisa estar logado na mesma conta Expo de quem roda o `npx expo start`.
