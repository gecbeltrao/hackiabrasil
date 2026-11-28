-- #11: o /entrar ignora maiúsculas e espaços no código da turma.
-- O código fica salvo já normalizado (' mat 10a ' -> 'MAT10A') e a busca é por igualdade.
-- Espaços = ASCII + não separável (U+00A0), a mesma regra de backend/app/routers/alunos.py.

-- Antes de alterar: aborta com mensagem clara se a normalização gerar código vazio,
-- inválido ou duplicado (turmas.codigo é unique).
do $$
declare
  ruins text;
begin
  select string_agg(format('%L -> %L', codigo, norm), ', ') into ruins
  from (
    select codigo, upper(regexp_replace(codigo, '[ \t\n\r\f\v ]', '', 'g')) as norm,
           count(*) over (partition by upper(regexp_replace(codigo, '[ \t\n\r\f\v ]', '', 'g'))) as n
    from turmas
  ) t
  where norm !~ '^[A-Z0-9-]+$' or n > 1;

  if ruins is not null then
    raise exception 'Códigos de turma vazios, inválidos ou que colidem ao normalizar: %. Corrija antes de rodar.', ruins;
  end if;
end $$;

update turmas set codigo = upper(regexp_replace(codigo, '[ \t\n\r\f\v ]', '', 'g'));

alter table turmas
  add constraint turmas_codigo_normalizado check (codigo ~ '^[A-Z0-9-]+$');
