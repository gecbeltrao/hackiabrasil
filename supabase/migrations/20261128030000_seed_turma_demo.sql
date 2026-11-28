-- Turma da demo (a da Ana). Mesmo código do app (app/src/data/demo.ts) e do CONTRATO.md.
-- Reexecutável: não duplica nem sobrescreve se a turma já existir.
insert into turmas (nome, codigo, assunto)
values ('1º Ano A', 'MAT10A', 'funcao_2grau')
on conflict (codigo) do nothing;
