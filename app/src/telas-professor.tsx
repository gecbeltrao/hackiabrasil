// Telas da professora (painel da turma). Mesma identidade "caderno" de ui.tsx.
// Tudo vem do backend: GET /professor/{id}, GET /turma/{id}/painel, GET /aluno/{id},
// POST /turmas, POST /modelos/previa e POST /modelos. Contagens e alerta são do código; a IA só escreve o texto.
import { Redirect, router } from 'expo-router';
import { useEffect, useState } from 'react';
import { Text, View } from 'react-native';

import { api, type Alerta, type Painel, type PreviaModelo, type Professor, type Status } from './api';
import { salvarSessao, useSessao } from './sessao';
import { cor, fonte } from './theme';
import {
  Bolha,
  BotaoPrimario,
  BotaoTexto,
  Caixinha,
  Campo,
  Cartao,
  Chip,
  Corpo,
  Etiqueta,
  Mono,
  Progresso,
  Rotulo,
  Sobretitulo,
  Subtitulo,
  Tela,
  Titulo,
  Topo,
} from './ui';
import { Abas, ABAS_PROFESSORA, EsperaApi, EtiquetaStatus, Itens, Linha, Numero, TituloCartao } from './ui-extra';
import { useApi } from './usar-api';

const voltar = () => (router.canGoBack() ? router.back() : router.replace('/professor'));
const pct = (parte: number, total: number) => (total ? Math.round((parte / total) * 100) : 0);
const LOGIN = '/login?perfil=professor' as const;

const NOMES_LACUNA: Record<string, string> = {
  sinal_menos_b: 'sinal de −b',
  delta_sinal: 'sinal no Δ',
  divide_so_raiz: 'divide só a raiz',
};

/** Professora logada + painel da turma aberta (ou da primeira com alerta). */
function useTurma() {
  const s = useSessao();
  const r = useApi<{ prof: Professor; painel: Painel } | null>(
    s.professorId
      ? async () => {
          const prof = await api.professor(s.professorId!);
          const turmaId =
            (s.turmaAtual && prof.turmas.some((t) => t.id === s.turmaAtual) && s.turmaAtual) ||
            (prof.turmas.find((t) => t.alertas.length) ?? prof.turmas[0])?.id;
          if (!turmaId) return null;
          if (turmaId !== s.turmaAtual) salvarSessao({ turmaAtual: turmaId });
          return { prof, painel: await api.painel(turmaId) };
        }
      : null,
    [s.professorId, s.turmaAtual],
  );
  return { ...r, logada: !!s.professorId };
}

function tituloHab(p: Painel, id?: string) {
  return p.habilidades.find((h) => h.id === id)?.titulo ?? id ?? '';
}

function principal(p: Painel): Alerta | undefined {
  return p.alertas[0];
}

function SemTurma() {
  return (
    <Tela rodape={<BotaoPrimario seta onPress={() => router.push('/professor/nova-turma')}>Criar turma</BotaoPrimario>}>
      <Titulo>Nenhuma turma ainda</Titulo>
      <Subtitulo>Crie uma turma e compartilhe o código com os alunos.</Subtitulo>
    </Tela>
  );
}

// ---------- 24 · Minhas turmas ----------

export function TelaTurmas() {
  const s = useSessao();
  const { dados: prof, erro, carregando, recarregar } = useApi(
    s.professorId ? () => api.professor(s.professorId!) : null,
    [s.professorId],
  );
  if (!s.professorId) return <Redirect href={LOGIN} />;
  const espera = <EsperaApi carregando={carregando} erro={erro} onTentar={recarregar} />;
  if (!prof) return espera;

  const comAlerta = prof.turmas.find((t) => t.alertas.length);
  const abrir = (id: string, rota: '/professor/turma' | '/professor/alerta' = '/professor/turma') => {
    salvarSessao({ turmaAtual: id });
    router.push(rota);
  };
  return (
    <Tela rodape={<Abas abas={ABAS_PROFESSORA} ativa="Turmas" />}>
      <Sobretitulo>{prof.nome}</Sobretitulo>
      <Titulo>Minhas turmas</Titulo>
      <Subtitulo>
        {prof.turmas.length} turmas · {prof.total_alunos} alunos
      </Subtitulo>
      {comAlerta ? (
        <Cartao tom="destaque">
          <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
            <Bolha icone="notifications-active" tamanho={48} />
            <Etiqueta tom="erro">Alerta da IA</Etiqueta>
          </View>
          <TituloCartao>{comAlerta.alertas[0].texto}</TituloCartao>
          <Corpo style={{ color: cor.texto2, fontSize: 15 }}>
            {comAlerta.nome}
            {comAlerta.alertas[0].acao ? ` · ${comAlerta.alertas[0].acao}` : ''}
          </Corpo>
          <BotaoPrimario seta onPress={() => abrir(comAlerta.id, '/professor/alerta')}>
            Ver alerta
          </BotaoPrimario>
        </Cartao>
      ) : null}
      {prof.turmas.map((t, i) => (
        <Linha
          key={t.id}
          icone="school"
          titulo={`${t.nome} · ${t.codigo}`}
          detalhe={`${t.total_alunos} alunos · ${t.assunto_titulo}`}
          onPress={() => abrir(t.id)}
          direita={
            t.alertas.length ? undefined : (
              <Text style={{ fontFamily: fonte.mao, fontSize: 15, color: cor.texto2 }}>sem alertas</Text>
            )
          }
          semente={100 + i}
        />
      ))}
      <BotaoTexto azul onPress={() => router.push('/professor/nova-turma')}>
        + Criar nova turma
      </BotaoTexto>
    </Tela>
  );
}

// ---------- 25 · Criar turma ----------

export function TelaNovaTurma() {
  const s = useSessao();
  const [nome, setNome] = useState('1º Ano C · Manhã');
  const [ano, setAno] = useState(1);
  const [criada, setCriada] = useState<{ codigo: string } | null>(null);
  const [enviando, setEnviando] = useState(false);
  const [erro, setErro] = useState<string | null>(null);
  if (!s.professorId) return <Redirect href={LOGIN} />;

  const criar = async () => {
    setEnviando(true);
    setErro(null);
    try {
      const t = await api.criarTurma({ professor_id: s.professorId!, nome: nome.trim(), ano });
      salvarSessao({ turmaAtual: t.id });
      setCriada(t);
    } catch (e) {
      setErro(e instanceof Error ? e.message : String(e));
    } finally {
      setEnviando(false);
    }
  };
  return (
    <Tela
      rodape={
        criada ? (
          <BotaoPrimario seta onPress={() => router.replace('/professor')}>
            Voltar para as turmas
          </BotaoPrimario>
        ) : (
          <BotaoPrimario seta carregando={enviando} desabilitado={!nome.trim()} onPress={criar}>
            Criar turma
          </BotaoPrimario>
        )
      }
    >
      <Topo esquerda="arrow-back" onEsquerda={voltar} centro="Nova turma" />
      <Titulo>Criar turma</Titulo>
      <Subtitulo>Os alunos entram só com o código. Sem senha e sem login.</Subtitulo>
      <Campo rotulo="Nome da turma" icone="badge" value={nome} onChangeText={setNome} editable={!criada} />
      <Rotulo>Ano</Rotulo>
      <View style={{ flexDirection: 'row', gap: 10 }}>
        {[1, 2, 3].map((n) => (
          <Chip key={n} icone="school" texto={`${n}º ano`} ativo={ano === n} onPress={() => !criada && setAno(n)} />
        ))}
      </View>
      <Rotulo>Assunto inicial</Rotulo>
      <Caixinha>
        <Bolha icone="functions" tamanho={36} />
        <Corpo style={{ flex: 1 }}>Função do 2º grau · 4 pré-requisitos mapeados</Corpo>
      </Caixinha>
      {erro ? <Corpo style={{ color: cor.erro }}>{erro}</Corpo> : null}
      <Cartao tom={criada ? 'destaque' : 'suave'} style={{ alignItems: 'center' }}>
        <Rotulo>{criada ? 'Turma criada! Compartilhe o código' : 'O código é gerado ao criar a turma'}</Rotulo>
        <Text style={{ fontFamily: fonte.titulo, fontSize: 44, letterSpacing: 8, color: cor.primaria }}>
          {criada ? criada.codigo : `MAT${ano}··`}
        </Text>
      </Cartao>
    </Tela>
  );
}

// ---------- 26 · Painel da turma ----------

export function TelaPainelTurma() {
  const { dados, erro, carregando, recarregar, logada } = useTurma();
  if (!logada) return <Redirect href={LOGIN} />;
  if (!dados) return carregando || erro ? <EsperaApi carregando={carregando} erro={erro} onTentar={recarregar} /> : <SemTurma />;
  const { prof, painel: p } = dados;
  const total = p.turma.total_alunos;
  const alerta = principal(p);
  const base = p.habilidades.find((h) => h.id === (alerta?.habilidade_base ?? 'regra_sinais')) ?? p.habilidades[0];
  return (
    <Tela
      rodape={
        <>
          <BotaoPrimario seta onPress={() => router.push('/professor/alunos')}>
            Lista de alunos ({total})
          </BotaoPrimario>
          <BotaoTexto azul onPress={() => router.push('/professor/atividade')}>
            + Anexar modelo de questão
          </BotaoTexto>
        </>
      }
    >
      <Topo esquerda="arrow-back" onEsquerda={voltar} centro={p.turma.codigo} />
      <Sobretitulo>Painel da turma</Sobretitulo>
      <Titulo>{p.turma.nome}</Titulo>
      <Subtitulo>
        {prof.materia} · {total} alunos{prof.escola ? ` · ${prof.escola}` : ''}
      </Subtitulo>
      {alerta ? (
        <Cartao tom="destaque">
          <Etiqueta tom="erro">Atenção imediata</Etiqueta>
          <TituloCartao>
            {pct(alerta.afetados, total)}% da turma trava no {NOMES_LACUNA[alerta.lacuna]}
          </TituloCartao>
          <BotaoPrimario seta onPress={() => router.push('/professor/alerta')}>
            Abrir alerta e plano
          </BotaoPrimario>
        </Cartao>
      ) : (
        <Cartao tom="cinza">
          <Etiqueta tom="cinza">Sem alertas</Etiqueta>
          <Corpo style={{ color: cor.texto2, fontSize: 15 }}>Nenhuma lacuna atinge 30% da turma agora.</Corpo>
        </Cartao>
      )}
      {base ? (
        <View style={{ flexDirection: 'row', gap: 14 }}>
          <Cartao tom="suave" style={{ flex: 1 }}>
            <Numero valor={base.dominam} rotulo={`dominam ${base.titulo.toLowerCase()} (${pct(base.dominam, total)}%)`} />
          </Cartao>
          <Cartao tom="cinza" style={{ flex: 1 }}>
            <Numero valor={base.travados} rotulo={`precisam revisar a base (${pct(base.travados, total)}%)`} />
          </Cartao>
        </View>
      ) : null}
      <Cartao tom="suave">
        <Rotulo>Assunto da semana</Rotulo>
        <TituloCartao>{p.turma.assunto_titulo}</TituloCartao>
        {p.habilidades.map((h) => (
          <View key={h.id} style={{ gap: 4 }}>
            <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
              <Text style={{ fontFamily: fonte.textoMedio, fontSize: 15, color: cor.texto }}>{h.titulo}</Text>
              <Text style={{ fontFamily: fonte.mao, fontSize: 16, color: cor.texto2 }}>
                {h.dominam}/{total}
              </Text>
            </View>
            <Progresso valor={h.dominam} passos={Math.max(total, 1)} />
          </View>
        ))}
        <BotaoTexto azul onPress={() => router.push('/professor/diagnostico')}>
          Ver diagnóstico completo
        </BotaoTexto>
      </Cartao>
    </Tela>
  );
}

// ---------- 27 · Alerta da IA ----------

export function TelaAlerta() {
  const { dados, erro, carregando, recarregar, logada } = useTurma();
  const [enviado, setEnviado] = useState(false);
  if (!logada) return <Redirect href={LOGIN} />;
  if (!dados) return carregando || erro ? <EsperaApi carregando={carregando} erro={erro} onTentar={recarregar} /> : <SemTurma />;
  const p = dados.painel;
  const alerta = principal(p);
  if (!alerta)
    return (
      <Tela>
        <Topo esquerda="arrow-back" onEsquerda={voltar} centro="Alerta da IA" />
        <Titulo>Sem alertas</Titulo>
        <Subtitulo>Nenhuma lacuna atinge 30% da {p.turma.nome} agora.</Subtitulo>
      </Tela>
    );
  const ajudantes = p.alunos.filter((a) => alerta.ajudantes.includes(a.apelido)).slice(0, alerta.ajudantes.length);
  return (
    <Tela
      rodape={
        <BotaoPrimario seta={!enviado} desabilitado={enviado} onPress={() => setEnviado(true)}>
          {enviado ? `Enviado a ${alerta.afetados} alunos` : `Enviar reforço (${alerta.afetados})`}
        </BotaoPrimario>
      }
    >
      <Topo esquerda="arrow-back" onEsquerda={voltar} centro="Alerta da IA" />
      <Sobretitulo>Diagnóstico da turma · {p.turma.nome}</Sobretitulo>
      <Titulo>Raiz do problema</Titulo>
      <Cartao tom="destaque">
        <Bolha icone="lightbulb-outline" />
        <TituloCartao>{alerta.texto}</TituloCartao>
        {alerta.raciocinio ? (
          <>
            <Rotulo>Raciocínio que a IA encontrou</Rotulo>
            <Caixinha>
              <Mono>{alerta.raciocinio}</Mono>
              <Etiqueta tom="erro">atenção ao sinal</Etiqueta>
            </Caixinha>
          </>
        ) : null}
        {alerta.evidencia ? <Corpo style={{ color: cor.texto2, fontSize: 15 }}>{alerta.evidencia}</Corpo> : null}
      </Cartao>
      {alerta.acao ? (
        <Cartao tom="suave">
          <Rotulo>Ação sugerida</Rotulo>
          <TituloCartao>{alerta.acao}</TituloCartao>
          <Itens itens={alerta.passos} />
        </Cartao>
      ) : null}
      {ajudantes.length ? (
        <Cartao tom="cinza">
          <Rotulo>Podem ajudar em duplas</Rotulo>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
            {ajudantes.map((a) => (
              <Chip key={a.id} icone="person-outline" texto={a.apelido} ativo={false} onPress={() => router.push(`/professor/aluno/${a.id}`)} />
            ))}
          </View>
        </Cartao>
      ) : null}
    </Tela>
  );
}

// ---------- 28 · Diagnóstico por pré-requisito ----------

export function TelaDiagnosticoTurma() {
  const { dados, erro, carregando, recarregar, logada } = useTurma();
  if (!logada) return <Redirect href={LOGIN} />;
  if (!dados) return carregando || erro ? <EsperaApi carregando={carregando} erro={erro} onTentar={recarregar} /> : <SemTurma />;
  const p = dados.painel;
  const total = p.turma.total_alunos;
  const alerta = principal(p);
  return (
    <Tela rodape={<Abas abas={ABAS_PROFESSORA} ativa="Diagnóstico" />}>
      <Sobretitulo>
        {p.turma.nome} · {p.turma.assunto_titulo}
      </Sobretitulo>
      <Titulo>Diagnóstico da turma</Titulo>
      <Subtitulo>Os erros em funções vêm de bases de anos anteriores. Veja onde a turma está.</Subtitulo>
      {p.habilidades.map((h) => {
        const st: Status = h.travados ? 'travado' : h.aprendendo ? 'aprendendo' : 'domina';
        return (
          <Cartao key={h.id} tom={h.travados ? 'destaque' : 'suave'}>
            <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 10 }}>
              <TituloCartao>{h.titulo}</TituloCartao>
              <EtiquetaStatus status={st} texto={h.travados ? 'Lacuna' : h.aprendendo ? 'Em desenvolvimento' : 'Base sólida'} />
            </View>
            <Progresso valor={h.dominam} passos={Math.max(total, 1)} />
            <Corpo style={{ color: cor.texto2, fontSize: 15 }}>
              {h.dominam} de {total} dominam ({pct(h.dominam, total)}%)
              {h.travados ? ` · ${h.travados} com lacuna` : ''}
              {h.aprendendo ? ` · ${h.aprendendo} aprendendo` : ''}
            </Corpo>
          </Cartao>
        );
      })}
      {alerta ? (
        <BotaoTexto azul onPress={() => router.push('/professor/alerta')}>
          Ver o alerta de {tituloHab(p, alerta.habilidade_base).toLowerCase()}
        </BotaoTexto>
      ) : null}
    </Tela>
  );
}

// ---------- 29 · Lista de alunos ----------

export function TelaAlunos() {
  const { dados, erro, carregando, recarregar, logada } = useTurma();
  const [filtro, setFiltro] = useState<'travado' | 'domina' | 'todos'>('travado');
  if (!logada) return <Redirect href={LOGIN} />;
  if (!dados) return carregando || erro ? <EsperaApi carregando={carregando} erro={erro} onTentar={recarregar} /> : <SemTurma />;
  const p = dados.painel;
  const foco = principal(p)?.habilidade_base ?? [...p.habilidades].sort((a, b) => b.travados - a.travados)[0]?.id ?? '';
  const statusEm = (a: (typeof p.alunos)[number]) => a.habilidades[foco] ?? 'aprendendo';
  const qtd = (st: Status) => p.alunos.filter((a) => statusEm(a) === st).length;
  const lista = p.alunos.filter((a) => filtro === 'todos' || statusEm(a) === filtro);
  return (
    <Tela rodape={<Abas abas={ABAS_PROFESSORA} ativa="Alunos" />}>
      <Sobretitulo>{p.turma.nome}</Sobretitulo>
      <Titulo>Alunos</Titulo>
      <Subtitulo>Agrupados pela raiz da dificuldade: {tituloHab(p, foco).toLowerCase()}.</Subtitulo>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
        <Chip icone="priority-high" texto={`Com lacuna (${qtd('travado')})`} ativo={filtro === 'travado'} onPress={() => setFiltro('travado')} />
        <Chip icone="check" texto={`Dominam (${qtd('domina')})`} ativo={filtro === 'domina'} onPress={() => setFiltro('domina')} />
        <Chip icone="groups" texto={`Todos (${p.alunos.length})`} ativo={filtro === 'todos'} onPress={() => setFiltro('todos')} />
      </View>
      {lista.map((a, i) => (
        <Linha
          key={a.id}
          titulo={a.apelido}
          detalhe={`${a.questoes_feitas} questões · ${Math.round(a.taxa_acerto * 100)}% de acerto`}
          direita={<EtiquetaStatus status={statusEm(a)} />}
          onPress={() => router.push(`/professor/aluno/${a.id}`)}
          semente={200 + i}
        />
      ))}
      {!lista.length ? <Subtitulo centro>Ninguém neste grupo.</Subtitulo> : null}
    </Tela>
  );
}

// ---------- 30 · Perfil do aluno ----------

export function TelaAlunoDetalhe({ id }: { id: string }) {
  const { dados: a, erro, carregando, recarregar } = useApi(() => api.aluno(id), [id]);
  if (!a) {
    if (erro?.includes('não encontrado'))
      return (
        <Tela>
          <Topo esquerda="arrow-back" onEsquerda={voltar} />
          <Titulo>Aluno não encontrado</Titulo>
        </Tela>
      );
    return <EsperaApi carregando={carregando} erro={erro} onTentar={recarregar} />;
  }
  const st = a.status;
  const lacuna = a.habilidades.find((h) => h.status === 'travado');
  return (
    <Tela>
      <Topo esquerda="arrow-back" onEsquerda={voltar} centro={a.turma?.nome ?? 'Estudo livre'} />
      <Sobretitulo>Registro pedagógico</Sobretitulo>
      <Titulo>{a.apelido}</Titulo>
      <View style={{ flexDirection: 'row', gap: 14 }}>
        <Cartao tom="suave" style={{ flex: 1 }}>
          <Numero valor={a.questoes_feitas} rotulo="questões feitas" />
        </Cartao>
        <Cartao tom="suave" style={{ flex: 1 }}>
          <Numero valor={`${Math.round(a.taxa_acerto * 100)}%`} rotulo="taxa de acerto" />
        </Cartao>
      </View>
      <Cartao tom={st === 'travado' ? 'destaque' : 'cinza'}>
        <EtiquetaStatus status={st} texto={st === 'travado' ? 'Precisa revisar a base' : st === 'aprendendo' ? 'Em aprendizagem' : 'Pode ajudar colegas'} />
        <TituloCartao>
          {st === 'travado' && lacuna ? `Lacuna em ${lacuna.titulo.toLowerCase()}` : st === 'aprendendo' ? 'No caminho certo' : 'Base consolidada'}
        </TituloCartao>
        <Corpo style={{ color: cor.texto2, fontSize: 15 }}>
          Interesses usados nas questões: {a.gostos.length ? a.gostos.join(', ') : 'nenhum escolhido'}.
        </Corpo>
      </Cartao>
      <Rotulo>Pré-requisitos</Rotulo>
      {a.habilidades.map((h, i) => (
        <Linha key={h.id} titulo={h.titulo} detalhe={h.descricao ?? undefined} direita={<EtiquetaStatus status={h.status} />} semente={300 + i} />
      ))}
    </Tela>
  );
}

// ---------- 31 · Anexar modelo de questão / criar atividade ----------

export function TelaAtividade() {
  const { dados, erro, carregando, recarregar, logada } = useTurma();
  const [coef, setCoef] = useState({ a: '1', b: '-5', c: '6' });
  const [contexto, setContexto] = useState('Altura da bola num chute');
  const [prazo, setPrazo] = useState('2 dias');
  const [aprovado, setAprovado] = useState(false);
  const [publicado, setPublicado] = useState(false);
  const [enviando, setEnviando] = useState(false);
  const [previa, setPrevia] = useState<{ ok: true; dados: PreviaModelo } | { ok: false; motivo: string } | null>(null);
  const n = (s: string) => Number(s.trim().replace(',', '.').replace('−', '-'));
  const valores = { a: n(coef.a), b: n(coef.b), c: n(coef.c) };
  const inteiros = Object.values(valores).every(Number.isInteger);
  const habilidade = dados?.painel.turma.assunto ?? 'funcao_2grau';

  useEffect(() => {
    if (!inteiros) return;
    let vivo = true;
    const t = setTimeout(() => {
      api
        .previaModelo({ habilidade_id: habilidade, ...valores })
        .then((d) => vivo && setPrevia({ ok: true, dados: d }))
        .catch((e: unknown) => vivo && setPrevia({ ok: false, motivo: e instanceof Error ? e.message : String(e) }));
    }, 350);
    return () => {
      vivo = false;
      clearTimeout(t);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [coef.a, coef.b, coef.c, habilidade]);

  if (!logada) return <Redirect href={LOGIN} />;
  if (!dados) return carregando || erro ? <EsperaApi carregando={carregando} erro={erro} onTentar={recarregar} /> : <SemTurma />;
  const p = dados.painel;
  const previaAtual = inteiros ? previa : { ok: false as const, motivo: 'Use números inteiros em a, b e c.' };

  const publicar = async () => {
    setEnviando(true);
    try {
      await api.criarModelo({ habilidade_id: habilidade, ...valores, contexto_base: contexto.trim(), turma_id: p.turma.id });
      setPublicado(true);
    } catch (e) {
      setPrevia({ ok: false, motivo: e instanceof Error ? e.message : String(e) });
    } finally {
      setEnviando(false);
    }
  };
  return (
    <Tela
      rodape={
        publicado ? (
          <BotaoPrimario seta onPress={() => router.replace('/professor/turma')}>
            Atividade publicada · ver turma
          </BotaoPrimario>
        ) : (
          <BotaoPrimario seta carregando={enviando} desabilitado={!previaAtual?.ok || !aprovado} onPress={publicar}>
            Publicar para a turma
          </BotaoPrimario>
        )
      }
    >
      <Topo esquerda="arrow-back" onEsquerda={voltar} centro="Nova atividade" />
      <Titulo>Modelo de questão</Titulo>
      <Subtitulo>Você aprova os números uma vez. A IA só troca o contexto para cada aluno; o gabarito é calculado pelo código.</Subtitulo>
      <Caixinha>
        <Bolha icone="groups" tamanho={36} />
        <Corpo style={{ flex: 1 }}>
          {p.turma.nome} · {p.turma.total_alunos} alunos · {p.turma.assunto_titulo}
        </Corpo>
      </Caixinha>
      <Rotulo>Coeficientes da equação</Rotulo>
      <Mono>ax² + bx + c = 0</Mono>
      <View style={{ flexDirection: 'row', gap: 10 }}>
        {(['a', 'b', 'c'] as const).map((k) => (
          <View key={k} style={{ flex: 1 }}>
            <Campo rotulo={k} keyboardType="numbers-and-punctuation" value={coef[k]} onChangeText={(t) => setCoef((v) => ({ ...v, [k]: t }))} />
          </View>
        ))}
      </View>
      <Campo rotulo="Contexto base" icone="edit" value={contexto} onChangeText={setContexto} />
      <Cartao tom="suave">
        <Rotulo>Prévia das alternativas (SymPy)</Rotulo>
        {!previaAtual ? (
          <Corpo style={{ color: cor.texto2 }}>Calculando…</Corpo>
        ) : previaAtual.ok ? (
          <>
            <Mono>{previaAtual.dados.expressao} = 0</Mono>
            {previaAtual.dados.alternativas.map((alt) => (
              <View key={alt.id} style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
                <Text style={{ fontFamily: fonte.titulo, fontSize: 18, color: cor.tinta, width: 22 }}>{alt.id}</Text>
                <Text style={{ flex: 1, fontFamily: fonte.mao, fontSize: 19, color: alt.correta ? cor.certo : cor.tinta }}>{alt.texto}</Text>
                {alt.correta ? (
                  <EtiquetaStatus status="domina" texto="gabarito" />
                ) : (
                  <Etiqueta tom="cinza">{NOMES_LACUNA[alt.lacuna ?? ''] ?? alt.lacuna ?? 'erro'}</Etiqueta>
                )}
              </View>
            ))}
          </>
        ) : (
          <Corpo style={{ color: cor.erro }}>{previaAtual.motivo}</Corpo>
        )}
      </Cartao>
      <Rotulo>Prazo</Rotulo>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
        {['2 dias', '5 dias', '1 semana'].map((pz) => (
          <Chip key={pz} icone="event" texto={pz} ativo={prazo === pz} onPress={() => setPrazo(pz)} />
        ))}
      </View>
      <Chip icone="verified" texto="Conferi os números e aprovo este modelo" ativo={aprovado} onPress={() => setAprovado((v) => !v)} />
    </Tela>
  );
}
