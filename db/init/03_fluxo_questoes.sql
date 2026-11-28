-- Aplicar também em volumes já inicializados: o Postgres só roda db/init na primeira subida.
begin;

alter table alunos add column if not exists memoria jsonb;

create table if not exists modelos (
  id uuid primary key default gen_random_uuid(),
  habilidade_id text not null,
  a integer not null,
  b integer not null,
  c integer not null,
  contexto_base text,
  criado_em timestamptz not null default now(),
  unique (habilidade_id, a, b, c)
);

alter table modelos add column if not exists criado_em timestamptz not null default now();

insert into modelos (habilidade_id, a, b, c)
values ('funcao_2grau', 1, -5, 6)
on conflict do nothing;

create table if not exists questoes (
  id uuid primary key default gen_random_uuid(),
  aluno_id uuid not null references alunos (id) on delete cascade,
  modelo_id text not null,
  habilidade_id text not null,
  enunciado text not null,
  contexto_base text not null,
  expressao text not null,
  alternativas jsonb not null,
  gabarito text not null,
  resolucao jsonb,
  origem_id uuid references questoes (id) on delete cascade,
  lacuna_revisada text
);

create table if not exists respostas (
  id uuid primary key default gen_random_uuid(),
  aluno_id uuid not null references alunos (id) on delete cascade,
  questao_id uuid not null references questoes (id) on delete cascade,
  alternativa_id text not null,
  correta boolean not null,
  lacuna text,
  proxima_habilidade text,
  resolucao text,
  criada_em timestamptz not null default now(),
  ordem bigint generated always as identity
);

create index if not exists questoes_aluno_idx on questoes (aluno_id);
create index if not exists questoes_origem_idx on questoes (origem_id);
create index if not exists respostas_aluno_ordem_idx on respostas (aluno_id, ordem desc);
create index if not exists respostas_questao_idx on respostas (questao_id);

commit;
