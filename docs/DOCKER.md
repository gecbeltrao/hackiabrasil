# Docker — Plataforma de Ensino Adaptativo (HackIA Brasil)

Guia rápido para subir **API (FastAPI)** e **Web (Expo exportado em Nginx)** com um único comando.

## Pré-requisitos

- Docker Engine / Docker Desktop com **Docker Compose v2+** (`docker compose version`)

## Configuração inicial

1. Copie o arquivo de variáveis do backend:
   ```bash
   cp backend/.env.example backend/.env
   ```
2. Preencha `backend/.env` se tiver as credenciais:
   - `DEVIN_API_KEY` — geração de texto com Devin (opcional; se vazia ou sem internet, a API continua subindo e respondendo `/health`)
   - `DATABASE_URL` — já definido pelo Compose para o serviço `db` (`postgresql://hackia:hackia@db:5432/hackiabrasil`); o valor do `.env` (com `localhost`) só vale rodando a API fora do Docker
   - `APP_MODULE` — módulo do FastAPI (padrão `main:app`, compatível com `uvicorn main:app` rodando a partir de `backend/` importando `app.routers`; pode ser sobrescrito para `app.main:app` se necessário)

> Mesmo sem criar `backend/.env`, o Compose sobe normalmente (`required: false`) usando os padrões.

## Subir o ambiente

```bash
docker compose up --build
```

Para rodar em segundo plano e parar depois:

```bash
docker compose up -d --build
docker compose down
```

### URLs

- **API (FastAPI):** http://localhost:8000
- **Healthcheck:** http://localhost:8000/health
- **Swagger / OpenAPI:** http://localhost:8000/docs
- **Web (App Expo):** http://localhost:8080

## Preparação antes do evento (baixar imagens com internet)

Com internet estável antes da apresentação, faça o build antecipado para deixar imagens e dependências em cache local:

```bash
docker compose build
```

Depois disso, no dia do evento, basta subir sem rebuild:

```bash
docker compose up -d
```

## Banco (Postgres no Docker)

O serviço `db` (Postgres 16) sobe junto e, na primeira vez, roda `db/init/*.sql` (schema + turma da demo `MAT10A`). Só o banco: `docker compose up -d db`. Recriar do zero: `docker compose down -v && docker compose up -d db`.

## Troubleshooting

- **Porta 8000 ou 8080 ocupada:** sobrescreva via variável de ambiente sem editar o YAML:
  ```bash
  API_PORT=8001 WEB_PORT=8081 EXPO_PUBLIC_API_URL=http://localhost:8001 docker compose up --build
  ```
- **Devin sem chave ou sem internet:** a API sobe normalmente e `/health` retorna `{"status":"ok"}`; falhas externas não derrubam o container.
- **Erro de cache após mudar dependências (`requirements.txt` ou `package.json`):**
  ```bash
  docker compose build --no-cache
  ```
- **Confirmar que o `docker-compose.yml` está válido:**
  ```bash
  docker compose config
  ```
