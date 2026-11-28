// Telas do aluno que ficam fora do fluxo da questão (o fluxo está em telas.tsx).
// Mesma identidade "caderno" de ui.tsx.
import { router } from 'expo-router';
import { useState } from 'react';
import { Text, View } from 'react-native';

import {
  ana,
  anaDepois,
  assunto,
  assuntosLivres,
  atividades,
  CITACAO_FREIRE,
  escola,
  notificacoes,
  prerequisitos,
  professora,
  progresso,
  recadoProfessora,
  turmaDemo,
} from './data/demo';
import { lerSessao } from './sessao';
import { cor, fonte } from './theme';
import {
  Bolha,
  BotaoPrimario,
  BotaoTexto,
  Caixinha,
  Cartao,
  Chip,
  Corpo,
  Etiqueta,
  Icone,
  Progresso,
  Rotulo,
  Sobretitulo,
  Subtitulo,
  Tela,
  Titulo,
  Topo,
} from './ui';
import { Abas, ABAS_ALUNO, BotaoIcone, Citacao, EtiquetaStatus, Linha, Numero, Opcao, TituloCartao } from './ui-extra';

const voltar = () => (router.canGoBack() ? router.back() : router.replace('/aluno/inicio'));

// ---------- 01 · Boas-vindas ----------

export function TelaBoasVindas() {
  return (
    <Tela rodape={<BotaoPrimario seta onPress={() => router.push('/perfil')}>Começar agora</BotaoPrimario>}>
      <View style={{ alignItems: 'center', gap: 14, marginTop: 16 }}>
        <Bolha icone="explore" tamanho={88} />
        <Etiqueta tom="cinza">● Ensino investigativo</Etiqueta>
      </View>
      <Titulo>Aprenda no seu ritmo, a partir do que você ama.</Titulo>
      <Subtitulo>Uma plataforma que entende onde você trava e conecta os assuntos ao seu dia a dia.</Subtitulo>
      <Cartao tom="destaque">
        <View style={{ flexDirection: 'row', gap: 16 }}>
          <Bolha icone="psychology" tamanho={48} />
          <View style={{ flex: 1, gap: 4 }}>
            <TituloCartao>Diagnóstico de raciocínio</TituloCartao>
            <Corpo style={{ color: cor.texto2, fontSize: 15 }}>Descobrimos a raiz da sua dúvida, não só se a resposta está certa.</Corpo>
          </View>
        </View>
      </Cartao>
      <Cartao tom="suave">
        <View style={{ flexDirection: 'row', gap: 16 }}>
          <Bolha icone="interests" tamanho={48} />
          <View style={{ flex: 1, gap: 4 }}>
            <TituloCartao>Contexto do seu mundo</TituloCartao>
            <Corpo style={{ color: cor.texto2, fontSize: 15 }}>Questões com os esportes, músicas e jogos que você curte.</Corpo>
          </View>
        </View>
      </Cartao>
    </Tela>
  );
}

// ---------- 02 · Perfil (aluno ou professora) ----------

export function TelaPerfil() {
  const [perfil, setPerfil] = useState<'aluno' | 'professora'>('aluno');
  return (
    <Tela
      rodape={
        <BotaoPrimario seta onPress={() => router.push(perfil === 'aluno' ? '/aluno' : '/professor')}>
          {perfil === 'aluno' ? 'Continuar como estudante' : 'Continuar como professora'}
        </BotaoPrimario>
      }
    >
      <Topo esquerda="arrow-back" onEsquerda={() => router.back()} />
      <Titulo>Como você vai usar o AdaptIA?</Titulo>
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
        ativa={perfil === 'professora'}
        onPress={() => setPerfil('professora')}
        semente={32}
      />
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

// ---------- 14/15 · Assunto e pré-requisitos (modo livre) ----------

export function TelaAssunto({
  onVoltar,
  onComecar,
  carregando,
}: {
  onVoltar: () => void;
  onComecar: () => void;
  carregando?: boolean;
}) {
  const [id, setId] = useState<string>(assunto.id);
  const sel = assuntosLivres.find(a => a.id === id)!;
  const aluno = lerSessao().apelido === ana.apelido ? ana : null;
  return (
    <Tela
      rodape={
        <>
          <BotaoPrimario seta carregando={carregando} desabilitado={!sel.revisado} onPress={onComecar}>
            Começar diagnóstico
          </BotaoPrimario>
          {!sel.revisado ? <Subtitulo centro>Na demo, só Função do 2º grau tem questões.</Subtitulo> : null}
        </>
      }
    >
      <Topo esquerda="arrow-back" onEsquerda={onVoltar} centro={<Etiqueta tom="cinza">Estudo livre</Etiqueta>} />
      <Titulo>O que você quer estudar?</Titulo>
      <Subtitulo>Antes de começar, a IA mostra o que esse assunto exige.</Subtitulo>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
        {assuntosLivres.map(a => (
          <Chip key={a.id} icone={a.revisado ? 'functions' : 'auto-awesome'} texto={a.nome} ativo={a.id === id} onPress={() => setId(a.id)} />
        ))}
      </View>
      <Cartao tom="destaque">
        <Sobretitulo>{sel.revisado ? 'Mapa revisado por professores' : 'Mapa gerado pela IA agora'}</Sobretitulo>
        <TituloCartao>{sel.nome}</TituloCartao>
        {sel.revisado ? <Text style={{ fontFamily: fonte.mono, fontSize: 22, color: cor.primaria }}>{assunto.formula}</Text> : null}
      </Cartao>
      <Rotulo>Pré-requisitos ({sel.prerequisitos.length})</Rotulo>
      {sel.revisado
        ? prerequisitos.map((p, i) => (
            <Linha
              key={p.id}
              titulo={p.nome}
              detalhe={p.descricao}
              semente={40 + i}
              direita={aluno ? <EtiquetaStatus status={aluno.status[p.id]} /> : null}
            />
          ))
        : sel.prerequisitos.map((p, i) => <Linha key={p} titulo={p} detalhe="Sugerido pela IA" semente={50 + i} />)}
    </Tela>
  );
}

// ---------- 07 · Ponto de partida (depois de entrar na turma) — etapa do fluxo ----------

export function TelaPartida({ tema, onComecar }: { tema: string; onComecar: () => void }) {
  return (
    <Tela rodape={<BotaoPrimario seta onPress={onComecar}>Começar</BotaoPrimario>}>
      <Progresso valor={4} passos={4} />
      <Etiqueta tom="cinza">✓ Turma encontrada</Etiqueta>
      <Titulo>Seu ponto de partida</Titulo>
      <Subtitulo>
        {turmaDemo.nome} · {professora.nome} · {escola.nome}
      </Subtitulo>
      <Cartao tom="destaque">
        <Sobretitulo>Assunto da turma</Sobretitulo>
        <TituloCartao>{assunto.nome}</TituloCartao>
        <Text style={{ fontFamily: fonte.mono, fontSize: 22, color: cor.primaria }}>{assunto.formula}</Text>
        <Corpo style={{ color: cor.texto2, fontSize: 15 }}>{prerequisitos.length} pré-requisitos mapeados: {prerequisitos.map(p => p.nome.toLowerCase()).join(', ')}.</Corpo>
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
  const s = lerSessao();
  const [modo, setModo] = useState<'turma' | 'livre'>('turma');
  const p = progresso(anaDepois);
  return (
    <Tela rodape={<Abas abas={ABAS_ALUNO} ativa="Início" />}>
      <Topo
        centro={<Text style={{ fontFamily: fonte.titulo, fontSize: 22, color: cor.tinta }}>AdaptIA</Text>}
        direita={
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <BotaoIcone icone="notifications-none" rotulo="Notificações" aviso onPress={() => router.push('/aluno/notificacoes')} />
          </View>
        }
      />
      <View style={{ flexDirection: 'row', gap: 10 }}>
        <Chip icone="groups" texto="Modo turma" ativo={modo === 'turma'} onPress={() => setModo('turma')} />
        <Chip icone="explore" texto="Estudo livre" ativo={modo === 'livre'} onPress={() => setModo('livre')} />
      </View>
      <Titulo>Olá, {s.apelido}</Titulo>
      {modo === 'turma' ? (
        <>
          <Subtitulo>
            {turmaDemo.nome} · {professora.nome}
          </Subtitulo>
          <Cartao tom="destaque">
            <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
              <Bolha icone="star-outline" tamanho={44} />
              <Etiqueta>Prazo: {atividades[0].prazo}</Etiqueta>
            </View>
            <TituloCartao>{atividades[0].titulo}</TituloCartao>
            <Corpo style={{ color: cor.texto2, fontSize: 15 }}>{atividades[0].questoes} questões com o tema que você escolheu.</Corpo>
            <BotaoPrimario seta onPress={() => router.push('/aluno')}>
              Iniciar atividade
            </BotaoPrimario>
          </Cartao>
          <Cartao tom="suave">
            <View style={{ flexDirection: 'row', gap: 14 }}>
              <Bolha icone="chat-bubble-outline" tamanho={40} />
              <View style={{ flex: 1, gap: 4 }}>
                <Corpo>{recadoProfessora}</Corpo>
                <Text style={{ fontFamily: fonte.mao, fontSize: 16, color: cor.texto2 }}>{professora.nome}</Text>
              </View>
            </View>
          </Cartao>
        </>
      ) : (
        <>
          <Subtitulo>Continue de onde parou ou explore outro assunto.</Subtitulo>
          <Cartao tom="destaque">
            <Etiqueta>Em andamento</Etiqueta>
            <TituloCartao>{assunto.nome}</TituloCartao>
            <Progresso valor={p.feitos} passos={p.total} />
            <Corpo style={{ color: cor.texto2, fontSize: 15 }}>
              {p.feitos} de {p.total} pré-requisitos dominados
            </Corpo>
            <BotaoPrimario seta onPress={() => router.push('/aluno/assunto')}>
              Continuar
            </BotaoPrimario>
          </Cartao>
        </>
      )}
      <Linha icone="cached" titulo="Revisão: regra de sinais" detalhe="3 min · firmar o −(−b)" onPress={() => router.push('/aluno/assunto')} semente={61} />
      <Linha icone="settings" titulo="Preferências" detalhe={`Interesses: ${s.gostos.join(', ')}`} onPress={() => router.push('/aluno/configuracoes')} semente={62} />
    </Tela>
  );
}

// ---------- 12/13 · Trilha ----------

const ICONE_STATUS: Record<string, Icone> = { dominado: 'check', aprendendo: 'play-arrow', travado: 'priority-high' };

export function TelaTrilha() {
  const a = anaDepois;
  return (
    <Tela rodape={<Abas abas={ABAS_ALUNO} ativa="Trilha" />}>
      <Sobretitulo>Matemática · 1º ano</Sobretitulo>
      <Titulo>Minha trilha</Titulo>
      <Subtitulo>O caminho até função do 2º grau, a partir do que você já sabe.</Subtitulo>
      {prerequisitos.map((p, i) => (
        <Linha
          key={p.id}
          icone={ICONE_STATUS[a.status[p.id]]}
          titulo={p.nome}
          detalhe={p.descricao}
          direita={<EtiquetaStatus status={a.status[p.id]} />}
          semente={70 + i}
        />
      ))}
      <Cartao tom="destaque">
        <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
          <Etiqueta>Em estudo</Etiqueta>
          <Text style={{ fontFamily: fonte.mao, fontSize: 18, color: cor.texto2 }}>questão 1 de {atividades[0].questoes}</Text>
        </View>
        <TituloCartao>{assunto.nome}</TituloCartao>
        <Progresso valor={1} passos={atividades[0].questoes} />
        <BotaoPrimario seta onPress={() => router.push('/aluno')}>
          Continuar
        </BotaoPrimario>
      </Cartao>
      <Linha icone="lock-outline" titulo="Vértice e máximos" detalhe="Próximo passo depois de função do 2º grau" semente={79} />
    </Tela>
  );
}

// ---------- 23 · Atividades ----------

export function TelaAtividades() {
  const [filtro, setFiltro] = useState<'pendente' | 'concluida'>('pendente');
  const lista = atividades.filter(a => a.status === filtro);
  const qtd = (s: string) => atividades.filter(a => a.status === s).length;
  return (
    <Tela rodape={<Abas abas={ABAS_ALUNO} ativa="Atividades" />}>
      <Titulo>Atividades</Titulo>
      <Subtitulo>Tarefas da turma e reforços sugeridos pela IA.</Subtitulo>
      <View style={{ flexDirection: 'row', gap: 10 }}>
        <Chip icone="pending-actions" texto={`Pendentes (${qtd('pendente')})`} ativo={filtro === 'pendente'} onPress={() => setFiltro('pendente')} />
        <Chip icone="task-alt" texto={`Concluídas (${qtd('concluida')})`} ativo={filtro === 'concluida'} onPress={() => setFiltro('concluida')} />
      </View>
      {lista.map((a, i) => (
        <Cartao key={a.id} tom={i === 0 && filtro === 'pendente' ? 'destaque' : 'suave'}>
          <Etiqueta tom={a.origem === 'ia' ? 'cinza' : 'branco'}>{a.origem === 'ia' ? 'Sugerida pela IA' : `Turma · ${professora.nome}`}</Etiqueta>
          <TituloCartao>{a.titulo}</TituloCartao>
          <Corpo style={{ color: cor.texto2, fontSize: 15 }}>
            {a.feitas} de {a.questoes} questões{a.prazo ? ` · prazo ${a.prazo}` : ''}
          </Corpo>
          <Progresso valor={a.feitas} passos={a.questoes} />
          {a.status === 'pendente' ? (
            <BotaoPrimario seta onPress={() => router.push(a.origem === 'ia' ? '/aluno/assunto' : '/aluno')}>
              {a.origem === 'ia' ? 'Praticar' : 'Começar'}
            </BotaoPrimario>
          ) : null}
        </Cartao>
      ))}
      <Cartao tom="cinza" style={{ flexDirection: 'row', alignItems: 'center', gap: 16, padding: 18 }}>
        <Bolha icone="spa" tamanho={40} />
        <Corpo style={{ flex: 1 }}>Aqui errar não tira ponto: cada erro mostra o que revisar.</Corpo>
      </Cartao>
    </Tela>
  );
}

// ---------- 22 · Meu progresso ----------

export function TelaProgresso() {
  const antes = progresso(ana);
  const depois = progresso(anaDepois);
  const superadas = prerequisitos.filter(p => ana.status[p.id] !== 'dominado' && anaDepois.status[p.id] === 'dominado');
  return (
    <Tela rodape={<Abas abas={ABAS_ALUNO} ativa="Progresso" />}>
      <Titulo>Meu progresso</Titulo>
      <Subtitulo>
        {turmaDemo.nome} · {assunto.nome}
      </Subtitulo>
      <Cartao tom="destaque">
        <Sobretitulo>Evolução de hoje</Sobretitulo>
        <Numero valor={superadas.length} rotulo={superadas.length === 1 ? 'dificuldade superada' : 'dificuldades superadas'} />
        <Etiqueta>Regra de sinais revisada</Etiqueta>
      </Cartao>
      <View style={{ flexDirection: 'row', gap: 14 }}>
        <Cartao tom="suave" style={{ flex: 1 }}>
          <Numero valor={`${depois.feitos}/${depois.total}`} rotulo="pré-requisitos dominados" />
        </Cartao>
        <Cartao tom="suave" style={{ flex: 1 }}>
          <Numero valor={`${depois.pct}%`} rotulo={`do assunto (era ${antes.pct}%)`} />
        </Cartao>
      </View>
      <Rotulo>Histórico</Rotulo>
      {superadas.map((p, i) => (
        <Linha key={p.id} icone="check" titulo={p.nome} detalhe="Superada hoje, depois da questão original" semente={80 + i} />
      ))}
      <Citacao {...CITACAO_FREIRE} />
    </Tela>
  );
}

// ---------- 33 · Notificações ----------

export function TelaNotificacoes() {
  const [filtro, setFiltro] = useState<'todas' | 'professora' | 'ia'>('todas');
  const [lidas, setLidas] = useState(false);
  const lista = notificacoes.filter(n => filtro === 'todas' || n.origem === filtro);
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
            {!n.lida && !lidas ? <Etiqueta tom="erro">nova</Etiqueta> : null}
          </View>
          <TituloCartao>{n.titulo}</TituloCartao>
          <Corpo style={{ color: cor.texto2, fontSize: 15 }}>{n.texto}</Corpo>
          <Text style={{ fontFamily: fonte.mao, fontSize: 15, color: cor.texto2 }}>{n.quando}</Text>
        </Cartao>
      ))}
    </Tela>
  );
}

// ---------- 32 · Configurações ----------

const INTERESSES: { id: string; texto: string; icone: Icone }[] = [
  { id: 'futebol', texto: 'Futebol', icone: 'sports-soccer' },
  { id: 'musica', texto: 'Música', icone: 'headphones' },
  { id: 'games', texto: 'Videogames', icone: 'sports-esports' },
  { id: 'skate', texto: 'Skate', icone: 'skateboarding' },
  { id: 'cinema', texto: 'Cinema', icone: 'movie' },
  { id: 'tecnologia', texto: 'Tecnologia', icone: 'terminal' },
  { id: 'arte', texto: 'Arte', icone: 'palette' },
];

const PREFERENCIAS = [
  { k: 'contexto', icone: 'interests', texto: 'Questões com os meus interesses' },
  { k: 'socratico', icone: 'psychology', texto: 'Pistas antes da resposta pronta' },
  { k: 'lembrete', icone: 'alarm', texto: 'Lembrete de revisão às 18:30' },
] as const satisfies readonly { k: string; icone: Icone; texto: string }[];

export function TelaConfiguracoes() {
  const s = lerSessao();
  const [gostos, setGostos] = useState<string[]>(s.gostos);
  const [prefs, setPrefs] = useState({ contexto: true, socratico: true, lembrete: true });
  const alternar = (id: string) => setGostos(g => (g.includes(id) ? g.filter(x => x !== id) : g.length < 3 ? [...g, id] : g));
  return (
    <Tela>
      <Topo esquerda="arrow-back" onEsquerda={voltar} centro="Configurações" />
      <Cartao tom="destaque">
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 16 }}>
          <Bolha icone="face" tamanho={56} />
          <View style={{ flex: 1 }}>
            <TituloCartao>{s.apelido}</TituloCartao>
            <Corpo style={{ color: cor.texto2, fontSize: 15 }}>
              {turmaDemo.nome} · {escola.nome}
            </Corpo>
          </View>
        </View>
      </Cartao>
      <Rotulo>Interesses usados nas questões (até 3)</Rotulo>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
        {INTERESSES.map(i => (
          <Chip key={i.id} icone={i.icone} texto={i.texto} ativo={gostos.includes(i.id)} onPress={() => alternar(i.id)} />
        ))}
      </View>
      <Rotulo>Como a IA te ajuda</Rotulo>
      <View style={{ gap: 10 }}>
        {PREFERENCIAS.map(({ k, icone, texto }) => (
          <Chip key={k} icone={icone} texto={texto} ativo={prefs[k]} onPress={() => setPrefs(p => ({ ...p, [k]: !p[k] }))} />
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
        <BotaoTexto azul onPress={() => router.replace('/professor')}>
          Abrir como professora
        </BotaoTexto>
        <BotaoTexto onPress={() => router.replace('/')}>Sair</BotaoTexto>
      </Caixinha>
    </Tela>
  );
}
