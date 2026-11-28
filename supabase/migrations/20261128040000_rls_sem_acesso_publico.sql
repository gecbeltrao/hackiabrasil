-- Dados de alunos (menores de idade): ninguém lê o banco direto pela API pública.
-- O app fala só com o backend, e o backend usa a chave service_role (SUPABASE_KEY),
-- que ignora RLS. Com RLS ligado e sem policies, anon/authenticated não leem nem escrevem.
alter table turmas enable row level security;
alter table alunos enable row level security;
alter table habilidades enable row level security;
alter table modelos enable row level security;
alter table questoes enable row level security;
alter table respostas enable row level security;
alter table alertas enable row level security;

revoke all on turmas, alunos, habilidades, modelos, questoes, respostas, alertas from anon, authenticated;
