-- Foto da resolução (POST /resolucao/foto): o Devin lê o caderno e aponta o erro.
-- aluno_id/questao_id em texto para aceitar também os ids do mock do app ('a1', 'q1')
-- enquanto /questao e /responder não gravam no banco (#37).
-- (03_ fica para o 03_fluxo_questoes.sql do #37.)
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

create index on resolucoes (aluno_id);
