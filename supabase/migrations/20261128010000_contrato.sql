-- Alinha o banco ao CONTRATO.md (issue #7). Roda por cima de 20261128000000_esqueleto.sql.
-- Contrato: turmas(id, codigo, nome, assunto), alunos(...), habilidades(id, titulo, prerequisitos),
-- modelos(id, habilidade_id, a, b, c, contexto_base), questoes(...), respostas(..., criada_em).

-- Mapa de pré-requisitos. Ids usados pelo contrato; o time de conteúdo revisa títulos e mapa.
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

-- turmas: assunto_id -> assunto
alter table turmas rename column assunto_id to assunto;
update turmas set assunto = 'funcao_2grau' where assunto not in (select id from habilidades);
alter table turmas add constraint turmas_assunto_fkey foreign key (assunto) references habilidades (id);

-- modelos_questao -> modelos (o modelo é por habilidade, não por turma)
alter table modelos_questao rename to modelos;
alter table modelos rename column enunciado to contexto_base;
alter table modelos add column habilidade_id text not null default 'funcao_2grau' references habilidades (id);
alter table modelos alter column habilidade_id drop default;
alter table modelos drop column turma_id;
alter table modelos drop column aprovado;

-- questoes: extensões ao contrato — habilidade_id (devolvido por /questao), expressao e
-- voltar_para (questão original, para o "voltar" depois da questão da base).
-- alternativas (jsonb) guarda [{id, texto, lacuna}] — a lacuna e o gabarito ficam só no banco.
alter table questoes rename column prerequisito_id to habilidade_id;
update questoes set habilidade_id = 'funcao_2grau'
  where habilidade_id is null or habilidade_id not in (select id from habilidades);
alter table questoes alter column habilidade_id set not null;
alter table questoes add constraint questoes_habilidade_id_fkey foreign key (habilidade_id) references habilidades (id);
alter table questoes add column expressao text not null default '';
alter table questoes alter column expressao drop default;
alter table questoes add column voltar_para uuid references questoes (id) on delete set null;

-- respostas: criado_em -> criada_em; resolucao continua opcional
alter table respostas rename column criado_em to criada_em;
update respostas set lacuna = null
  where lacuna not in ('sinal_menos_b', 'delta_sinal', 'divide_so_raiz');
alter table respostas add constraint respostas_lacuna_check
  check (lacuna is null or lacuna in ('sinal_menos_b', 'delta_sinal', 'divide_so_raiz'));

-- alertas: extensão ao contrato, cache do texto escrito pelo Devin (evita chamar a IA a cada refresh do painel)
delete from alertas; -- é só cache: o painel reescreve
alter table alertas drop column total;
alter table alertas add column ajudantes text[] not null default '{}';
alter table alertas add constraint alertas_turma_lacuna_key unique (turma_id, lacuna);

create index on questoes (aluno_id);
create index on questoes (voltar_para);
create index on respostas (questao_id);
create index on respostas (aluno_id, lacuna);
