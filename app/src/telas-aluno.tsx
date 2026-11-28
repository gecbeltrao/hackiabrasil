// Telas do aluno que ficam fora do fluxo da questão (o fluxo está em telas.tsx),
// mais o login e o cadastro de demonstração. Os dados vêm do backend
// (GET /aluno/{id}, GET /assuntos, POST /login). Mesma identidade "caderno" de ui.tsx.
import { Redirect, router } from 'expo-router';
import { useState } from 'react';
import { Text, View } from 'react-native';

import { api, type AlunoDetalhe, type Status } from './api';
import { sair, salvarSessao, useSessao } from './sessao';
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
  Icone,
  PostIt,
  Progresso,
  Rotulo,
  Sobretitulo,
  Subtitulo,
  Tela,
  Titulo,
  Topo,
} from './ui';
import { LogoLacuna } from './desenhos';
import { TEMAS } from './temas';
import { Abas, ABAS_ALUNO, BotaoIcone, Citacao, EsperaApi, EtiquetaStatus, Linha, Numero, Opcao, TituloCartao } from './ui-extra';
import { useApi } from './usar-api';

const voltar = () => (router.canGoBack() ? router.back() : router.replace('/aluno/inicio'));

const CITACAO_FREIRE = {
  texto: 'Ensinar não é transferir conhecimento, mas criar as possibilidades para a sua produção.',
  autor: 'Paulo Freire, Pedagogia da Autonomia',
};

/** Contas criadas pelo seed (db/init/05_seed_demo.sql). Sem senha na demo. */
export const CONTAS_DEMO = {
  aluno: { login: 'ana@adaptia.demo', nome: 'Ana · 1º Ano A' },
  professor: { login: 'mariana@adaptia.demo', nome: 'Profa. Mariana' },
} as const;

// ---------- 01 · Boas-vindas ----------

export function TelaBoasVindas() {
  return (
    <Tela rodape={<BotaoPrimario seta onPress={() => router.push('/perfil')}>Começar agora</BotaoPrimario>}>
      <View style={{ alignItems: 'center', gap: 14, marginTop: 16 }}>
        <View accessible accessibilityRole="image" accessibilityLabel="lacuna.AI">
          <LogoLacuna largura={300} />
        </View>
        <Etiqueta tom="cinza">● Ensino investigativo</Etiqueta>
      </View>
      <Titulo>Aprenda no seu ritmo, a partir do que você ama.</Titulo>
      <Subtitulo>Uma plataforma que entende onde você trava e conecta os assuntos ao seu dia a dia.</Subtitulo>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 14, marginTop: 8 }}>
        <PostIt cor="amarelo" inclinacao={-2.5} icone="psychology" titulo="Diagnóstico de raciocínio">
          Descobrimos a raiz da sua dúvida, não só se a resposta está certa.
        </PostIt>
        <PostIt cor="rosa" inclinacao={2} icone="interests" titulo="Contexto do seu mundo">
          Questões com os esportes, músicas e jogos que você curte.
        </PostIt>
      </View>
    </Tela>
  );
}

// ---------- 02 · Perfil (aluno ou professora) ----------

export function TelaPerfil() {
  const [perfil, setPerfil] = useState<'aluno' | 'professor'>('aluno');
  const criar = () => {
    sair();
    router.push(perfil === 'aluno' ? '/aluno' : '/professor/cadastro');
  };
  return (
    <Tela
      rodape={
        <>
          <BotaoPrimario seta onPress={() => router.push(`/login?perfil=${perfil}`)}>
            {perfil === 'aluno' ? 'Entrar como estudante' : 'Entrar como professora'}
          </BotaoPrimario>
          <BotaoTexto azul onPress={criar}>
            Criar conta
          </BotaoTexto>
        </>
      }
    >
      <Topo esquerda="arrow-back" onEsquerda={() => router.back()} />
      <Titulo>Como você vai usar o lacuna.AI?</Titulo>
      <Subtitulo>Mostramos as ferramentas certas para quem aprende e para quem ensina.</Subtitulo>
      <Opcao
        icone="school"
        titulo="Sou estudante"
        texto="Quero superar dificuldades, praticar com temas do meu interesse e acompanhar minha evolução."
        ativa={perfil === 'aluno'}
        onPress={() => setPerfil('aluno')}
        semente={31}
      />
      <Opcao
        icone="co-present"
        titulo="Sou professora / professor"
        texto="Quero acompanhar minhas turmas, receber alertas de lacunas e anexar modelos de questão."
        ativa={perfil === 'professor'}
        onPress={() => setPerfil('professor')}
        semente={32}
      />
    </Tela>
  );
}

// ---------- 03 · Entrar (conta da demo, sem senha) ----------

const SEM_CONTA = { alunoId: null, professorId: null, gostos: [], turmaId: null, assunto: null, turmaAtual: null };

export function TelaLogin({ perfil }: { perfil: 'aluno' | 'professor' }) {
  const [login, setLogin] = useState('');
  const [erro, setErro] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);
  const demo = CONTAS_DEMO[perfil];

  const entrar = async (valor: string) => {
    setEnviando(true);
    setErro(null);
    try {
      const c = await api.login(valor.trim());
      if (c.perfil === 'professor') {
        salvarSessao({ ...SEM_CONTA, perfil: 'professor', professorId: c.id, nome: c.nome });
        router.replace('/professor');
      } else {
        salvarSessao({ ...SEM_CONTA, perfil: 'aluno', alunoId: c.id, nome: c.nome, gostos: c.gostos, turmaId: c.turma_id, assunto: c.assunto });
        router.replace('/aluno/inicio');
      }
    } catch (e) {
      setErro(e instanceof Error ? e.message : String(e));
    } finally {
      setEnviando(false);
    }
  };
  return (
    <Tela
      rodape={
        <BotaoPrimario seta carregando={enviando} desabilitado={!login.trim()} onPress={() => entrar(login)}>
          Entrar
        </BotaoPrimario>
      }
    >
      <Topo esquerda="arrow-back" onEsquerda={() => (router.canGoBack() ? router.back() : router.replace('/perfil'))} />
      <Titulo>{perfil === 'aluno' ? 'Entrar como estudante' : 'Entrar como professora'}</Titulo>
      <Subtitulo>Na demo não há senha: basta o e-mail da conta.</Subtitulo>
      <Campo
        rotulo="E-mail"
        icone="mail-outline"
        value={login}
        onChangeText={setLogin}
        autoCapitalize="none"
        autoCorrect={false}
        keyboardType="email-address"
        onSubmitEditing={() => login.trim() && entrar(login)}
      />
      {erro ? <Corpo style={{ color: cor.erro }}>{erro}</Corpo> : null}
      <Cartao tom="suave">
        <Rotulo>Conta de demonstração</Rotulo>
        <TituloCartao>{demo.nome}</TituloCartao>
        <Text style={{ fontFamily: fonte.mono, fontSize: 16, color: cor.primaria }}>{demo.login}</Text>
        <BotaoTexto
          azul
          onPress={() => {
            setLogin(demo.login);
            entrar(demo.login);
          }}
        >
          Entrar com esta conta
        </BotaoTexto>
      </Cartao>
    </Tela>
  );
}

// ---------- 03b · Criar conta da professora (grava no banco; entra pelo e-mail, sem senha) ----------

export function TelaCadastroProfessora() {
  const [nome, setNome] = useState('');
  const [email, setEmail] = useState('');
  const [escola, setEscola] = useState('');
  const [erro, setErro] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);
  const emailOk = /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.trim());

  const criar = async () => {
    setEnviando(true);
    setErro(null);
    try {
      const c = await api.criarProfessora({ nome: nome.trim(), login: email.trim(), escola: escola.trim() || undefined });
      salvarSessao({ ...SEM_CONTA, perfil: 'professor', professorId: c.id, nome: c.nome });
      router.replace('/professor');
    } catch (e) {
      setErro(e instanceof Error ? e.message : String(e));
    } finally {
      setEnviando(false);
    }
  };

  return (
    <Tela
      rodape={
        <BotaoPrimario seta carregando={enviando} desabilitado={!nome.trim() || !emailOk} onPress={criar}>
          Criar conta
        </BotaoPrimario>
      }
    >
      <Topo esquerda="arrow-back" onEsquerda={() => (router.canGoBack() ? router.back() : router.replace('/perfil'))} />
      <Titulo>Criar conta de professora</Titulo>
      <Subtitulo>Na demo não há senha: depois você entra só com este e-mail.</Subtitulo>
      <Campo rotulo="Nome" icone="badge" value={nome} onChangeText={setNome} />
      <Campo
        rotulo="E-mail"
        icone="mail-outline"
        value={email}
        onChangeText={setEmail}
        autoCapitalize="none"
        keyboardType="email-address"
      />
      <Campo rotulo="Escola (opcional)" icone="school" value={escola} onChangeText={setEscola} />
      {email.trim() && !emailOk ? <Corpo style={{ color: cor.erro, fontSize: 15 }}>Confira o e-mail.</Corpo> : null}
      {erro ? <Corpo style={{ color: cor.erro, fontSize: 15 }}>{erro}</Corpo> : null}
      <Cartao tom="suave">
        <TituloCartao>Quer ver a demo com dados?</TituloCartao>
        <Text style={{ fontFamily: fonte.mono, fontSize: 16, color: cor.primaria }}>{CONTAS_DEMO.professor.login}</Text>
        <Corpo style={{ color: cor.texto2, fontSize: 15 }}>Essa conta já tem 6 turmas e 240 alunos no banco.</Corpo>
      </Cartao>
    </Tela>
  );
}

// ---------- 05 · Modo (turma ou estudo livre) — etapa do fluxo ----------

export function TelaModo({ onVoltar, onTurma, onLivre }: { onVoltar: () => void; onTurma: () => void; onLivre: () => void }) {
  return (
    <Tela>
      <Topo esquerda="arrow-back" onEsquerda={onVoltar} />
      <Progresso valor={3} passos={4} />
      <Titulo>Como quer começar hoje?</Titulo>
      <Subtitulo>Você pode alternar entre os dois modos quando quiser.</Subtitulo>
      <Cartao tom="destaque">
        <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
          <Bolha icone="groups" tamanho={48} />
          <Etiqueta>Com a turma</Etiqueta>
        </View>
        <TituloCartao>Entrar em uma turma</TituloCartao>
        <Corpo style={{ color: cor.texto2, fontSize: 15 }}>Estude o assunto que a professora definiu, com o código da turma.</Corpo>
        <BotaoPrimario seta onPress={onTurma}>
          Tenho um código
        </BotaoPrimario>
      </Cartao>
      <Cartao tom="suave">
        <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
          <Bolha icone="explore" tamanho={48} />
          <Etiqueta tom="cinza">Individual</Etiqueta>
        </View>
        <TituloCartao>Estudo livre</TituloCartao>
        <Corpo style={{ color: cor.texto2, fontSize: 15 }}>Escolha qualquer assunto e veja o que ele exige antes de começar.</Corpo>
        <BotaoTexto azul onPress={onLivre}>
          Escolher um assunto
        </BotaoTexto>
      </Cartao>
    </Tela>
  );
}

// ---------- Dados do aluno logado ----------

/** GET /aluno/{id} do aluno da sessão. `semConta` quando ninguém entrou. */
function useAluno() {
  const s = useSessao();
  const r = useApi(s.alunoId ? () => api.aluno(s.alunoId!) : null, [s.alunoId]);
  return { ...r, semConta: !s.alunoId };
}

const LOGIN_ALUNO = '/login?perfil=aluno' as const;

function contar(a: AlunoDetalhe) {
  const feitos = a.habilidades.filter((h) => h.status === 'domina').length;
  const total = a.habilidades.length;
  return { feitos, total, pct: total ? Math.round((feitos / total) * 100) : 0 };
}

const ICONE_STATUS: Record<Status, Icone> = { domina: 'check', aprendendo: 'play-arrow', travado: 'priority-high' };

// ---------- 14/15 · Assunto e pré-requisitos (modo livre) ----------

export function TelaAssunto({
  onVoltar,
  onComecar,
  carregando,
}: {
  onVoltar: () => void;
  onComecar: (assunto: string) => void;
  carregando?: boolean;
}) {
  const s = useSessao();
  const { dados: assuntos, erro, carregando: buscando, recarregar } = useApi(() => api.assuntos(), []);
  const { dados: aluno } = useApi(s.alunoId ? () => api.aluno(s.alunoId!) : null, [s.alunoId]);
  const [id, setId] = useState('funcao_2grau');
  if (!assuntos) return <EsperaApi carregando={buscando} erro={erro} onTentar={recarregar} />;
  const sel = assuntos.find((a) => a.id === id) ?? assuntos[0];
  const status = (h: string): Status | undefined => aluno?.habilidades.find((x) => x.id === h)?.status;
  return (
    <Tela
      rodape={
        <BotaoPrimario seta carregando={carregando} onPress={() => onComecar(sel.id)}>
          Começar diagnóstico
        </BotaoPrimario>
      }
    >
      <Topo esquerda="arrow-back" onEsquerda={onVoltar} centro={<Etiqueta tom="cinza">Estudo livre</Etiqueta>} />
      <Titulo>O que você quer estudar?</Titulo>
      <Subtitulo>Antes de começar, mostramos o que esse assunto exige.</Subtitulo>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
        {assuntos.map((a) => (
          <Chip key={a.id} icone="functions" texto={a.titulo} ativo={a.id === sel.id} onPress={() => setId(a.id)} />
        ))}
      </View>
      <Cartao tom="destaque">
        <Sobretitulo>Mapa revisado (BNCC)</Sobretitulo>
        <TituloCartao>{sel.titulo}</TituloCartao>
        {sel.descricao ? <Text style={{ fontFamily: fonte.mono, fontSize: 22, color: cor.primaria }}>{sel.descricao}</Text> : null}
      </Cartao>
      <Rotulo>Pré-requisitos ({sel.prerequisitos.length})</Rotulo>
      {sel.prerequisitos.map((p, i) => {
        const st = status(p.id);
        return (
          <Linha key={p.id} titulo={p.titulo} detalhe={p.descricao ?? undefined} semente={40 + i} direita={st ? <EtiquetaStatus status={st} /> : null} />
        );
      })}
    </Tela>
  );
}

// ---------- 07 · Ponto de partida (depois de entrar na turma) — etapa do fluxo ----------

export function TelaPartida({ tema, alunoId, onComecar }: { tema: string; alunoId: string; onComecar: () => void }) {
  const { dados: a, erro, carregando, recarregar } = useApi(() => api.aluno(alunoId), [alunoId]);
  if (!a) return <EsperaApi carregando={carregando} erro={erro} onTentar={recarregar} />;
  return (
    <Tela rodape={<BotaoPrimario seta onPress={onComecar}>Começar</BotaoPrimario>}>
      <Progresso valor={4} passos={4} />
      <Etiqueta tom="cinza">✓ Turma encontrada</Etiqueta>
      <Titulo>Seu ponto de partida</Titulo>
      <Subtitulo>{[a.turma?.nome, a.turma?.professor, a.turma?.escola].filter(Boolean).join(' · ')}</Subtitulo>
      <Cartao tom="destaque">
        <Sobretitulo>Assunto da turma</Sobretitulo>
        <TituloCartao>{a.assunto_titulo}</TituloCartao>
        <Corpo style={{ color: cor.texto2, fontSize: 15 }}>
          {a.habilidades.length} pré-requisitos mapeados: {a.habilidades.map((h) => h.titulo.toLowerCase()).join(', ')}.
        </Corpo>
      </Cartao>
      <Cartao tom="suave">
        <View style={{ flexDirection: 'row', gap: 16 }}>
          <Bolha icone="document-scanner" tamanho={44} />
          <View style={{ flex: 1, gap: 4 }}>
            <TituloCartao>Diagnóstico rápido</TituloCartao>
            <Corpo style={{ color: cor.texto2, fontSize: 15 }}>
              1 questão sobre {tema.toLowerCase()} para ver como está a sua base. Errar faz parte: é assim que achamos o que revisar.
            </Corpo>
          </View>
        </View>
      </Cartao>
    </Tela>
  );
}

// ---------- 08–11 · Início (estudo livre / modo turma) ----------

export function TelaInicio() {
  const { dados: a, erro, carregando, recarregar, semConta } = useAluno();
  const [modo, setModo] = useState<'turma' | 'livre' | null>(null);
  if (semConta) return <Redirect href={LOGIN_ALUNO} />;
  if (!a) return <EsperaApi carregando={carregando} erro={erro} onTentar={recarregar} />;
  const m = modo ?? (a.turma ? 'turma' : 'livre');
  const p = contar(a);
  const lacuna = a.habilidades.find((h) => h.status === 'travado');
  const atividade = a.atividades[0];
  return (
    <Tela rodape={<Abas abas={ABAS_ALUNO} ativa="Início" />}>
      <Topo
        centro={<Text style={{ fontFamily: fonte.titulo, fontSize: 22, color: cor.tinta }}>lacuna.AI</Text>}
        direita={
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <BotaoIcone icone="notifications-none" rotulo="Notificações" aviso={!!lacuna || !!atividade} onPress={() => router.push('/aluno/notificacoes')} />
          </View>
        }
      />
      <View style={{ flexDirection: 'row', gap: 10 }}>
        {a.turma ? <Chip icone="groups" texto="Modo turma" ativo={m === 'turma'} onPress={() => setModo('turma')} /> : null}
        <Chip icone="explore" texto="Estudo livre" ativo={m === 'livre'} onPress={() => setModo('livre')} />
      </View>
      <Titulo>Olá, {a.apelido}</Titulo>
      {m === 'turma' && a.turma ? (
        <>
          <Subtitulo>{[a.turma.nome, a.turma.professor].filter(Boolean).join(' · ')}</Subtitulo>
          <Cartao tom="destaque">
            <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
              <Bolha icone="star-outline" tamanho={44} />
              <Etiqueta>{atividade ? 'Nova atividade' : 'Assunto da turma'}</Etiqueta>
            </View>
            <TituloCartao>{atividade?.titulo ?? a.assunto_titulo}</TituloCartao>
            <Corpo style={{ color: cor.texto2, fontSize: 15 }}>Questões com o tema que você escolheu.</Corpo>
            <BotaoPrimario seta onPress={() => router.push('/aluno')}>
              Iniciar atividade
            </BotaoPrimario>
          </Cartao>
        </>
      ) : (
        <>
          <Subtitulo>Continue de onde parou ou explore outro assunto.</Subtitulo>
          <Cartao tom="destaque">
            <Etiqueta>Em andamento</Etiqueta>
            <TituloCartao>{a.assunto_titulo}</TituloCartao>
            <Progresso valor={p.feitos} passos={Math.max(p.total, 1)} />
            <Corpo style={{ color: cor.texto2, fontSize: 15 }}>
              {p.feitos} de {p.total} pré-requisitos dominados
            </Corpo>
            <BotaoPrimario seta onPress={() => router.push('/aluno/assunto')}>
              Continuar
            </BotaoPrimario>
          </Cartao>
        </>
      )}
      {lacuna ? (
        <Linha
          icone="cached"
          titulo={`Revisão: ${lacuna.titulo.toLowerCase()}`}
          detalhe={lacuna.descricao ?? 'Revisar a base'}
          onPress={() => router.push('/aluno')}
          semente={61}
        />
      ) : null}
      <Linha
        icone="settings"
        titulo="Preferências"
        detalhe={`Interesses: ${a.gostos.length ? a.gostos.join(', ') : 'nenhum'}`}
        onPress={() => router.push('/aluno/configuracoes')}
        semente={62}
      />
    </Tela>
  );
}

// ---------- 12/13 · Trilha ----------

export function TelaTrilha() {
  const { dados: a, erro, carregando, recarregar, semConta } = useAluno();
  if (semConta) return <Redirect href={LOGIN_ALUNO} />;
  if (!a) return <EsperaApi carregando={carregando} erro={erro} onTentar={recarregar} />;
  const p = contar(a);
  return (
    <Tela rodape={<Abas abas={ABAS_ALUNO} ativa="Trilha" />}>
      <Sobretitulo>Matemática{a.turma ? ` · ${a.turma.nome}` : ''}</Sobretitulo>
      <Titulo>Minha trilha</Titulo>
      <Subtitulo>O caminho até {a.assunto_titulo.toLowerCase()}, a partir do que você já sabe.</Subtitulo>
      {a.habilidades.map((h, i) => (
        <Linha
          key={h.id}
          icone={ICONE_STATUS[h.status]}
          titulo={h.titulo}
          detalhe={h.descricao ?? undefined}
          direita={<EtiquetaStatus status={h.status} />}
          semente={70 + i}
        />
      ))}
      <Cartao tom="destaque">
        <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
          <Etiqueta>Em estudo</Etiqueta>
          <Text style={{ fontFamily: fonte.mao, fontSize: 18, color: cor.texto2 }}>
            {p.feitos} de {p.total} bases
          </Text>
        </View>
        <TituloCartao>{a.assunto_titulo}</TituloCartao>
        <Progresso valor={p.feitos} passos={Math.max(p.total, 1)} />
        <BotaoPrimario seta onPress={() => router.push('/aluno')}>
          Continuar
        </BotaoPrimario>
      </Cartao>
    </Tela>
  );
}

// ---------- 23 · Atividades ----------

type Atividade = { id: string; titulo: string; detalhe: string; origem: 'turma' | 'ia'; status: 'pendente' | 'concluida' };

/** Modelos publicados pela professora + diagnóstico do assunto + reforço por base (da memória do aluno). */
function atividadesDe(a: AlunoDetalhe): Atividade[] {
  const turma: Atividade[] = a.atividades.map((m) => ({
    id: m.id,
    titulo: m.titulo,
    detalhe: `Modelo publicado${a.turma?.professor ? ` por ${a.turma.professor}` : ''}`,
    origem: 'turma',
    status: 'pendente',
  }));
  const diagnostico: Atividade = {
    id: 'diagnostico',
    titulo: `Diagnóstico: ${a.assunto_titulo}`,
    detalhe: a.questoes_feitas ? `${a.questoes_feitas} questões respondidas` : 'Ainda não começou',
    origem: 'turma',
    status: a.questoes_feitas && !a.lacunas_abertas.length ? 'concluida' : 'pendente',
  };
  const reforcos: Atividade[] = a.questoes_feitas
    ? a.habilidades.map((h) => ({
        id: h.id,
        titulo: `Reforço: ${h.titulo.toLowerCase()}`,
        detalhe: h.status === 'domina' ? 'Base dominada' : h.status === 'travado' ? 'Lacuna encontrada no diagnóstico' : 'Em desenvolvimento',
        origem: 'ia',
        status: h.status === 'domina' ? 'concluida' : 'pendente',
      }))
    : [];
  return [...turma, diagnostico, ...reforcos];
}

export function TelaAtividades() {
  const { dados: a, erro, carregando, recarregar, semConta } = useAluno();
  const [filtro, setFiltro] = useState<'pendente' | 'concluida'>('pendente');
  if (semConta) return <Redirect href={LOGIN_ALUNO} />;
  if (!a) return <EsperaApi carregando={carregando} erro={erro} onTentar={recarregar} />;
  const todas = atividadesDe(a);
  const lista = todas.filter((x) => x.status === filtro);
  const qtd = (st: string) => todas.filter((x) => x.status === st).length;
  return (
    <Tela rodape={<Abas abas={ABAS_ALUNO} ativa="Atividades" />}>
      <Titulo>Atividades</Titulo>
      <Subtitulo>Tarefas da turma e reforços sugeridos pela IA.</Subtitulo>
      <View style={{ flexDirection: 'row', gap: 10 }}>
        <Chip icone="pending-actions" texto={`Pendentes (${qtd('pendente')})`} ativo={filtro === 'pendente'} onPress={() => setFiltro('pendente')} />
        <Chip icone="task-alt" texto={`Concluídas (${qtd('concluida')})`} ativo={filtro === 'concluida'} onPress={() => setFiltro('concluida')} />
      </View>
      {lista.map((x, i) => (
        <Cartao key={x.id} tom={i === 0 && filtro === 'pendente' ? 'destaque' : 'suave'}>
          <Etiqueta tom={x.origem === 'ia' ? 'cinza' : 'branco'}>
            {x.origem === 'ia' ? 'Sugerida pela IA' : a.turma ? `Turma · ${a.turma.professor ?? a.turma.nome}` : 'Estudo livre'}
          </Etiqueta>
          <TituloCartao>{x.titulo}</TituloCartao>
          <Corpo style={{ color: cor.texto2, fontSize: 15 }}>{x.detalhe}</Corpo>
          {x.status === 'pendente' ? (
            <BotaoPrimario seta onPress={() => router.push('/aluno')}>
              {x.origem === 'ia' ? 'Praticar' : 'Começar'}
            </BotaoPrimario>
          ) : null}
        </Cartao>
      ))}
      {!lista.length ? <Subtitulo centro>Nada por aqui.</Subtitulo> : null}
      <Cartao tom="cinza" style={{ flexDirection: 'row', alignItems: 'center', gap: 16, padding: 18 }}>
        <Bolha icone="spa" tamanho={40} />
        <Corpo style={{ flex: 1 }}>Aqui errar não tira ponto: cada erro mostra o que revisar.</Corpo>
      </Cartao>
    </Tela>
  );
}

// ---------- 22 · Meu progresso ----------

export function TelaProgresso() {
  const { dados: a, erro, carregando, recarregar, semConta } = useAluno();
  if (semConta) return <Redirect href={LOGIN_ALUNO} />;
  if (!a) return <EsperaApi carregando={carregando} erro={erro} onTentar={recarregar} />;
  const p = contar(a);
  return (
    <Tela rodape={<Abas abas={ABAS_ALUNO} ativa="Progresso" />}>
      <Titulo>Meu progresso</Titulo>
      <Subtitulo>{[a.turma?.nome, a.assunto_titulo].filter(Boolean).join(' · ')}</Subtitulo>
      <Cartao tom="destaque">
        <Sobretitulo>Até agora</Sobretitulo>
        <Numero valor={a.questoes_feitas} rotulo={a.questoes_feitas === 1 ? 'questão respondida' : 'questões respondidas'} />
        <Etiqueta>{Math.round(a.taxa_acerto * 100)}% de acerto</Etiqueta>
      </Cartao>
      <View style={{ flexDirection: 'row', gap: 14 }}>
        <Cartao tom="suave" style={{ flex: 1 }}>
          <Numero valor={`${p.feitos}/${p.total}`} rotulo="pré-requisitos dominados" />
        </Cartao>
        <Cartao tom="suave" style={{ flex: 1 }}>
          <Numero valor={`${p.pct}%`} rotulo="do assunto" />
        </Cartao>
      </View>
      <Rotulo>Bases</Rotulo>
      {a.habilidades.map((h, i) => (
        <Linha key={h.id} icone={ICONE_STATUS[h.status]} titulo={h.titulo} direita={<EtiquetaStatus status={h.status} />} semente={80 + i} />
      ))}
      {!a.questoes_feitas ? <Subtitulo centro>Responda o diagnóstico para ver suas bases.</Subtitulo> : null}
      <Citacao {...CITACAO_FREIRE} />
    </Tela>
  );
}

// ---------- 33 · Notificações ----------

type Aviso = { id: string; origem: 'professora' | 'ia'; icone: Icone; titulo: string; texto: string };

function avisosDe(a: AlunoDetalhe): Aviso[] {
  return [
    ...a.atividades.map(
      (m): Aviso => ({
        id: m.id,
        origem: 'professora',
        icone: 'menu-book',
        titulo: `Nova atividade: ${m.titulo}`,
        texto: `${a.turma?.professor ?? 'Sua professora'} publicou um modelo de questão para a turma.`,
      }),
    ),
    ...a.habilidades
      .filter((h) => h.status === 'travado')
      .map(
        (h): Aviso => ({
          id: `t-${h.id}`,
          origem: 'ia',
          icone: 'lightbulb-outline',
          titulo: `Revisão sugerida: ${h.titulo.toLowerCase()}`,
          texto: 'O diagnóstico encontrou uma lacuna nessa base.',
        }),
      ),
    ...a.habilidades
      .filter((h) => h.status === 'domina')
      .map(
        (h): Aviso => ({
          id: `d-${h.id}`,
          origem: 'ia',
          icone: 'check',
          titulo: `Você domina ${h.titulo.toLowerCase()}`,
          texto: 'Pode ajudar colegas nessa base.',
        }),
      ),
  ];
}

export function TelaNotificacoes() {
  const { dados: a, erro, carregando, recarregar, semConta } = useAluno();
  const [filtro, setFiltro] = useState<'todas' | 'professora' | 'ia'>('todas');
  const [lidas, setLidas] = useState(false);
  if (semConta) return <Redirect href={LOGIN_ALUNO} />;
  if (!a) return <EsperaApi carregando={carregando} erro={erro} onTentar={recarregar} />;
  const lista = avisosDe(a).filter((n) => filtro === 'todas' || n.origem === filtro);
  return (
    <Tela>
      <Topo esquerda="arrow-back" onEsquerda={voltar} centro="Notificações" />
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
        <Titulo>Avisos</Titulo>
        <BotaoTexto azul onPress={() => setLidas(true)}>
          {lidas ? 'Tudo lido' : 'Marcar como lidas'}
        </BotaoTexto>
      </View>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
        <Chip icone="inbox" texto="Todas" ativo={filtro === 'todas'} onPress={() => setFiltro('todas')} />
        <Chip icone="co-present" texto="Professora" ativo={filtro === 'professora'} onPress={() => setFiltro('professora')} />
        <Chip icone="auto-awesome" texto="IA" ativo={filtro === 'ia'} onPress={() => setFiltro('ia')} />
      </View>
      {lista.map((n, i) => (
        <Cartao key={n.id} tom={i === 0 ? 'destaque' : 'suave'}>
          <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
            <Bolha icone={n.icone} tamanho={44} />
            {!lidas && i === 0 ? <Etiqueta tom="erro">nova</Etiqueta> : null}
          </View>
          <TituloCartao>{n.titulo}</TituloCartao>
          <Corpo style={{ color: cor.texto2, fontSize: 15 }}>{n.texto}</Corpo>
        </Cartao>
      ))}
      {!lista.length ? <Subtitulo centro>Sem avisos por enquanto.</Subtitulo> : null}
    </Tela>
  );
}

// ---------- 32 · Configurações ----------

const PREFERENCIAS = [
  { k: 'contexto', icone: 'interests', texto: 'Questões com os meus interesses' },
  { k: 'socratico', icone: 'psychology', texto: 'Pistas antes da resposta pronta' },
  { k: 'lembrete', icone: 'alarm', texto: 'Lembrete de revisão às 18:30' },
] as const satisfies readonly { k: string; icone: Icone; texto: string }[];

export function TelaConfiguracoes() {
  const { dados: a, erro, carregando, recarregar, semConta } = useAluno();
  const [prefs, setPrefs] = useState({ contexto: true, socratico: true, lembrete: true });
  if (semConta) return <Redirect href={LOGIN_ALUNO} />;
  if (!a) return <EsperaApi carregando={carregando} erro={erro} onTentar={recarregar} />;
  return (
    <Tela>
      <Topo esquerda="arrow-back" onEsquerda={voltar} centro="Configurações" />
      <Cartao tom="destaque">
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 16 }}>
          <Bolha icone="face" tamanho={56} />
          <View style={{ flex: 1 }}>
            <TituloCartao>{a.apelido}</TituloCartao>
            <Corpo style={{ color: cor.texto2, fontSize: 15 }}>
              {a.turma ? [a.turma.nome, a.turma.escola].filter(Boolean).join(' · ') : 'Estudo livre'}
            </Corpo>
          </View>
        </View>
      </Cartao>
      <Rotulo>Interesses usados nas questões</Rotulo>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
        {TEMAS.filter((t) => a.gostos.includes(t.id)).map((t) => (
          <Chip key={t.id} icone={t.icone} texto={t.nome} ativo onPress={() => {}} />
        ))}
        {!a.gostos.length ? <Corpo style={{ color: cor.texto2 }}>Nenhum escolhido.</Corpo> : null}
      </View>
      <Rotulo>Como a IA te ajuda</Rotulo>
      <View style={{ gap: 10 }}>
        {PREFERENCIAS.map(({ k, icone, texto }) => (
          <Chip key={k} icone={icone} texto={texto} ativo={prefs[k]} onPress={() => setPrefs((p) => ({ ...p, [k]: !p[k] }))} />
        ))}
      </View>
      <Cartao tom="suave">
        <View style={{ flexDirection: 'row', gap: 14 }}>
          <Bolha icone="verified-user" tamanho={40} />
          <View style={{ flex: 1, gap: 4 }}>
            <TituloCartao>Seus dados</TituloCartao>
            <Corpo style={{ color: cor.texto2, fontSize: 15 }}>Guardamos só o apelido, seus gostos e as questões que você fez.</Corpo>
          </View>
        </View>
      </Cartao>
      <Caixinha>
        <BotaoTexto
          azul
          onPress={() => {
            sair();
            router.replace('/perfil');
          }}
        >
          Trocar de conta
        </BotaoTexto>
        <BotaoTexto
          onPress={() => {
            sair();
            router.replace('/');
          }}
        >
          Sair
        </BotaoTexto>
      </Caixinha>
    </Tela>
  );
}
