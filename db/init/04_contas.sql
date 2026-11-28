-- Contas da demo (sem senha: o hackathon não tem autenticação) e o que o painel precisa.
-- Idempotente: pode rodar também num volume já inicializado.
begin;

create table if not exists professores (
  id uuid primary key default gen_random_uuid(),
  nome text not null,
  -- Identificador de login da demo. Sem senha.
  login text not null unique,
  materia text not null default 'Matemática',
  escola text,
  cidade text,
  uf text,
  criado_em timestamptz not null default now()
);

alter table turmas add column if not exists professor_id uuid references professores (id) on delete set null;

-- Conta de demonstração do aluno (fictícia). Alunos que entram pelo código não têm login.
alter table alunos add column if not exists login text unique;

-- Descrição curta do pré-requisito, mostrada no app.
alter table habilidades add column if not exists descricao text;

update habilidades set descricao = v.descricao, titulo = v.titulo
from (values
  ('potencias', 'Potências', 'Quadrados e regras de expoente'),
  ('regra_sinais', 'Regra de sinais', 'O oposto de um negativo: −(−5) = +5'),
  ('fracoes', 'Frações', 'O denominador divide o numerador inteiro'),
  ('bhaskara', 'Fórmula de Bhaskara', 'Δ = b² − 4ac e x = (−b ± √Δ) / 2a'),
  ('equacao_2grau', 'Equação do 2º grau', 'ax² + bx + c = 0'),
  ('funcao_2grau', 'Função do 2º grau', 'f(x) = ax² + bx + c')
) as v (id, titulo, descricao)
where habilidades.id = v.id;

-- Mesmo mapa do catálogo (backend/app/services/questoes/matematica.py), que o painel usa.
update habilidades set prerequisitos = '{potencias,regra_sinais,fracoes,bhaskara}' where id = 'funcao_2grau';

-- Modelo publicado pela professora para uma turma (null = modelo geral da demo).
alter table modelos add column if not exists turma_id uuid references turmas (id) on delete cascade;
alter table modelos add column if not exists criado_em timestamptz not null default now();
-- Turmas diferentes podem publicar os mesmos coeficientes.
alter table modelos drop constraint if exists modelos_habilidade_id_a_b_c_key;

commit;
