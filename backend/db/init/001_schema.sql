-- Banco do AdaptIA no Postgres do docker-compose (substitui o Supabase).
-- É o ESTADO FINAL das migrações de supabase/migrations (feat/11-entrar), sem RLS
-- (não há API pública no banco: só o backend conecta) + a tabela `resolucoes`.
-- Roda sozinho na PRIMEIRA vez que o volume do banco é criado.
-- Mudou o schema? `docker compose down -v` e suba de novo (apaga os dados).
-- Dados de alunos (menores de idade): só apelido, gostos e histórico de questões.

create table habilidades (
  id text primary key,
  titulo text not null,
  prerequisitos text[] not null default '{}'
);

create table turmas (
  id uuid primary key default gen_random_uuid(),
  nome text not null,
  codigo text not null unique check (codigo ~ '^[A-Z0-9-]+$'), -- já normalizado: ' mat 10a ' -> 'MAT10A'
  assunto text not null default 'funcao_2grau' references habilidades (id),
  criado_em timestamptz not null default now()
);

create table alunos (
  id uuid primary key default gen_random_uuid(),
  apelido text not null,
  gostos text[] not null default '{}',
  turma_id uuid references turmas (id) on delete set null,
  criado_em timestamptz not null default now()
);

create table modelos (
  id uuid primary key default gen_random_uuid(),
  habilidade_id text not null references habilidades (id),
  a int not null,
  b int not null,
  c int not null,
  contexto_base text not null,
  criado_em timestamptz not null default now()
);

-- alternativas = [{id, texto, lacuna}]: a lacuna e o gabarito ficam só no banco.
create table questoes (
  id uuid primary key default gen_random_uuid(),
  aluno_id uuid not null references alunos (id) on delete cascade,
  modelo_id uuid references modelos (id) on delete set null,
  habilidade_id text not null references habilidades (id),
  enunciado text not null,
  expressao text not null,
  alternativas jsonb not null,
  gabarito text not null,
  voltar_para uuid references questoes (id) on delete set null,
  criado_em timestamptz not null default now()
);

-- Foto da resolução (POST /resolucao/foto). aluno_id/questao_id em texto para aceitar
-- também os ids do mock do app ('a1', 'q1') durante a integração.
create table resolucoes (
  id uuid primary key default gen_random_uuid(),
  aluno_id text not null,
  questao_id text not null,
  foto_path text not null,
  status text not null default 'processando' check (status in ('processando', 'pronta', 'erro')),
  resultado jsonb,          -- saída estruturada do Devin: {legivel, passos[], erro}
  mensagem text,            -- motivo quando status = 'erro'
  devin_url text,           -- sessão no app do Devin, para depurar
  criada_em timestamptz not null default now(),
  atualizada_em timestamptz not null default now()
);

create table respostas (
  id uuid primary key default gen_random_uuid(),
  questao_id uuid not null references questoes (id) on delete cascade,
  aluno_id uuid not null references alunos (id) on delete cascade,
  alternativa_id text not null,
  resolucao text,
  analise_id uuid references resolucoes (id) on delete set null,
  correta boolean not null,
  lacuna text check (lacuna is null or lacuna in ('sinal_menos_b', 'delta_sinal', 'divide_so_raiz')),
  criada_em timestamptz not null default now()
);

-- Cache do texto do alerta escrito pelo Devin (evita chamar a IA a cada refresh do painel).
create table alertas (
  id uuid primary key default gen_random_uuid(),
  turma_id uuid not null references turmas (id) on delete cascade,
  lacuna text not null,
  afetados int not null,
  texto text not null,
  ajudantes text[] not null default '{}',
  criado_em timestamptz not null default now(),
  unique (turma_id, lacuna)
);

create index on alunos (turma_id);
create index on questoes (aluno_id);
create index on questoes (voltar_para);
create index on respostas (questao_id);
create index on respostas (aluno_id, lacuna);
create index on resolucoes (aluno_id);
