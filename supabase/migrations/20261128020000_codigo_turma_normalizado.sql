-- #11: o /entrar ignora maiúsculas e espaços no código da turma.
-- O código fica salvo já normalizado ('1a - 2026' -> '1A-2026') e a busca é por igualdade.
update turmas set codigo = upper(regexp_replace(codigo, '\s', '', 'g'));
alter table turmas
  add constraint turmas_codigo_normalizado
  check (codigo = upper(regexp_replace(codigo, '\s', '', 'g')) and codigo <> '');
