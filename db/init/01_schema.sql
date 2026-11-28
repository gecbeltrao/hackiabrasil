-- Schema do banco da demo (Postgres no Docker). Formato em CONTRATO.md › Dados.
-- Alunos são menores de idade: guardamos só apelido, gostos e turma.

-- Mapa de pré-requisitos. Ids do contrato; o time de conteúdo revisa títulos e mapa.
create table habilidades (
  id text primary key,
  titulo text not null,
  prerequisitos text[] not null default '{}'
);

insert into habilidades (id, titulo, prerequisitos) values
  ('funcao_2grau', 'Função do 2º grau', '{potencias,regra_sinais,equacao_2grau,bhaskara}'),
  ('bhaskara', 'Fórmula de Bhaskara', '{regra_sinais,potencias,fracoes}'),
  ('equacao_2grau', 'Equação do 2º grau', '{potencias,regra_sinais}'),
  ('regra_sinais', 'Regra de sinais', '{}'),
  ('potencias', 'Potências', '{regra_sinais}'),
  ('fracoes', 'Frações', '{}');

create table turmas (
  id uuid primary key default gen_random_uuid(),
  nome text not null,
  -- Salvo já normalizado (maiúsculas, sem espaços): o /entrar busca por igualdade.
  codigo text not null unique check (codigo ~ '^[A-Z0-9-]+$'),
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
