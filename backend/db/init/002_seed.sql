-- Dados da demo: os MESMOS números do app (app/src/data/demo.ts) e do pitch.
-- Turma 1º Ano A (MAT10A), 38 alunos; 22 erram o sinal de −b (58% ≥ 30% → alerta).
-- O painel deve CALCULAR esses números a partir de `respostas`, não copiar daqui.

insert into habilidades (id, titulo, prerequisitos) values
  ('funcao_2grau', 'Função do 2º grau', '{potencias,regra_sinais,fracoes,bhaskara}'),
  ('bhaskara', 'Fórmula de Bhaskara', '{regra_sinais,potencias,fracoes}'),
  ('equacao_2grau', 'Equação do 2º grau', '{potencias,regra_sinais}'),
  ('regra_sinais', 'Regra de sinais', '{}'),
  ('potencias', 'Potências', '{regra_sinais}'),
  ('fracoes', 'Frações', '{}');

insert into turmas (nome, codigo, assunto) values
  ('1º Ano A', 'MAT10A', 'funcao_2grau'),
  ('1º Ano B', 'MAT10B', 'funcao_2grau');

-- Modelo aprovado pela professora: t² − 5t + 6 = 0 (raízes 2 e 3).
insert into modelos (habilidade_id, a, b, c, contexto_base) values
  ('funcao_2grau', 1, -5, 6, 'Altura da bola num chute: quando ela está a 6 m?');

-- 38 alunos do 1º Ano A, cada um com a questão da bola respondida.
-- ordem 1..22 marcaram C (sinal de −b, lacuna sinal_menos_b); 23..38 acertaram (B).
with lista (ordem, apelido, gostos) as (values
    (1, 'Ana', '{futebol,musica}'),
    (2, 'Lucas', '{games}'),
    (3, 'Júlia', '{skate}'),
    (4, 'Pedro', '{cinema}'),
    (5, 'Maria', '{tecnologia}'),
    (6, 'João', '{arte}'),
    (7, 'Larissa', '{futebol}'),
    (8, 'Davi', '{musica}'),
    (9, 'Isabela', '{games}'),
    (10, 'Rafael', '{skate}'),
    (11, 'Letícia', '{cinema}'),
    (12, 'Mateus', '{tecnologia}'),
    (13, 'Sofia', '{arte}'),
    (14, 'Enzo', '{futebol}'),
    (15, 'Yasmin', '{musica}'),
    (16, 'Thiago', '{games}'),
    (17, 'Clara', '{skate}'),
    (18, 'Vinícius', '{cinema}'),
    (19, 'Alice', '{tecnologia}'),
    (20, 'Bruno', '{arte}'),
    (21, 'Manuela', '{futebol}'),
    (22, 'Caio', '{musica}'),
    (23, 'Gabriel', '{games}'),
    (24, 'Beatriz', '{skate}'),
    (25, 'Camila', '{cinema}'),
    (26, 'Heitor', '{tecnologia}'),
    (27, 'Valentina', '{arte}'),
    (28, 'Arthur', '{futebol}'),
    (29, 'Lívia', '{musica}'),
    (30, 'Samuel', '{games}'),
    (31, 'Helena', '{skate}'),
    (32, 'Miguel', '{cinema}'),
    (33, 'Lara', '{tecnologia}'),
    (34, 'Gustavo', '{arte}'),
    (35, 'Giovanna', '{futebol}'),
    (36, 'Nicolas', '{musica}'),
    (37, 'Luana', '{games}'),
    (38, 'Felipe', '{skate}')
),
turma as (select id from turmas where codigo = 'MAT10A'),
modelo as (select id from modelos limit 1),
novos as (
  insert into alunos (apelido, gostos, turma_id)
  select apelido, gostos::text[], (select id from turma) from lista order by ordem
  returning id, apelido
),
numerados as (
  select n.id, l.ordem from novos n join lista l on l.apelido = n.apelido
),
qs as (
  insert into questoes (aluno_id, modelo_id, habilidade_id, enunciado, expressao, alternativas, gabarito)
  select id, (select id from modelo), 'funcao_2grau',
         'Num chute, a altura da bola é h(t) = −t² + 5t. Em quais instantes ela está a 6 m de altura?',
         't² − 5t + 6 = 0',
         '[{"id":"A","texto":"t = −1 s e t = 6 s","lacuna":"delta_sinal"},
           {"id":"B","texto":"t = 2 s e t = 3 s","lacuna":null},
           {"id":"C","texto":"t = −2 s e t = −3 s","lacuna":"sinal_menos_b"},
           {"id":"D","texto":"t = 4,5 s e t = 5,5 s","lacuna":"divide_so_raiz"}]'::jsonb,
         'B'
  from numerados
  returning id, aluno_id
)
insert into respostas (questao_id, aluno_id, alternativa_id, correta, lacuna)
select q.id, q.aluno_id,
       case when n.ordem <= 22 then 'C' else 'B' end,
       n.ordem > 22,
       case when n.ordem <= 22 then 'sinal_menos_b' end
from qs q join numerados n on n.id = q.aluno_id;
