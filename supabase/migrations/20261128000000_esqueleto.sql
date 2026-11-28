-- Esqueleto do banco. Sem autenticação na demo: o backend acessa com a service key.
-- Dados de alunos (menores de idade): só apelido, gostos e histórico de questões.

create table turmas (
  id uuid primary key default gen_random_uuid(),
  nome text not null,
  codigo text not null unique,
  assunto_id text not null default 'funcao_2grau',
  criado_em timestamptz not null default now()
);

create table alunos (
  id uuid primary key default gen_random_uuid(),
  apelido text not null,
  gostos text[] not null default '{}',
  turma_id uuid references turmas (id) on delete set null,
  criado_em timestamptz not null default now()
);

create table modelos_questao (
  id uuid primary key default gen_random_uuid(),
  turma_id uuid references turmas (id) on delete cascade,
  enunciado text not null,
  a int not null,
  b int not null,
  c int not null,
  aprovado boolean not null default true,
  criado_em timestamptz not null default now()
);

create table questoes (
  id uuid primary key default gen_random_uuid(),
  aluno_id uuid not null references alunos (id) on delete cascade,
  modelo_id uuid references modelos_questao (id) on delete set null,
  prerequisito_id text,
  enunciado text not null,
  alternativas jsonb not null,
  gabarito text not null,
  criado_em timestamptz not null default now()
);

create table respostas (
  id uuid primary key default gen_random_uuid(),
  questao_id uuid not null references questoes (id) on delete cascade,
  aluno_id uuid not null references alunos (id) on delete cascade,
  alternativa_id text not null,
  resolucao text,
  correta boolean not null,
  lacuna text,
  criado_em timestamptz not null default now()
);

create table alertas (
  id uuid primary key default gen_random_uuid(),
  turma_id uuid not null references turmas (id) on delete cascade,
  lacuna text not null,
  afetados int not null,
  total int not null,
  texto text not null,
  criado_em timestamptz not null default now()
);

create index on alunos (turma_id);
create index on respostas (aluno_id);
create index on alertas (turma_id);
