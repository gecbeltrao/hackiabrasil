// Telas da professora (painel da turma). Mesma identidade "caderno" de ui.tsx.
// Números e o texto do alerta vêm de data/demo.ts (derivados da lista de alunos).
import { router } from 'expo-router';
import { useState } from 'react';
import { Text, View } from 'react-native';

import {
  alertaDemo,
  alunos,
  assunto,
  contar,
  escola,
  pct,
  prerequisitos,
  previaModelo,
  professora,
  situacao,
  taxaAcerto,
  totalAlunosProfessora,
  turmaDemo,
  turmas,
  type Status,
} from './data/demo';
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
import { Abas, ABAS_PROFESSORA, EtiquetaStatus, Itens, Linha, Numero, TituloCartao } from './ui-extra';

const voltar = () => (router.canGoBack() ? router.back() : router.replace('/professor'));
const NOME_LACUNA = 'Regra de sinais';

// ---------- 24 · Minhas turmas ----------

export function TelaTurmas() {
  return (
    <Tela rodape={<Abas abas={ABAS_PROFESSORA} ativa="Turmas" />}>
      <Sobretitulo>{professora.nome}</Sobretitulo>
      <Titulo>Minhas turmas</Titulo>
      <Subtitulo>
        {turmas.length} turmas · {totalAlunosProfessora} alunos
      </Subtitulo>
      <Cartao tom="destaque">
        <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
          <Bolha icone="notifications-active" tamanho={48} />
          <Etiqueta tom="erro">Alerta da IA</Etiqueta>
        </View>
        <TituloCartao>{alertaDemo.texto}</TituloCartao>
        <Corpo style={{ color: cor.texto2, fontSize: 15 }}>
          {turmaDemo.nome} · {alertaDemo.acao}
        </Corpo>
        <BotaoPrimario seta onPress={() => router.push('/professor/alerta')}>
          Ver alerta
        </BotaoPrimario>
      </Cartao>
      {turmas.map((t, i) => (
        <Linha
          key={t.id}
          icone="school"
          titulo={`${t.nome} · ${t.codigo}`}
          detalhe={`${t.alunos} alunos · ${t.assunto}`}
          onPress={t.id === turmaDemo.id ? () => router.push('/professor/turma') : undefined}
          direita={t.id === turmaDemo.id ? undefined : <Text style={{ fontFamily: fonte.mao, fontSize: 15, color: cor.texto2 }}>sem alertas</Text>}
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
  const [nome, setNome] = useState('1º Ano C · Manhã');
  const [ano, setAno] = useState(1);
  const [pronta, setPronta] = useState(false);
  const codigo = `MAT${ano}0${String.fromCharCode(65 + (nome.length % 6))}`;
  return (
    <Tela
      rodape={
        pronta ? (
          <BotaoPrimario seta onPress={() => router.replace('/professor')}>
            Voltar para as turmas
          </BotaoPrimario>
        ) : (
          <BotaoPrimario seta desabilitado={!nome.trim()} onPress={() => setPronta(true)}>
            Criar turma
          </BotaoPrimario>
        )
      }
    >
      <Topo esquerda="arrow-back" onEsquerda={voltar} centro="Nova turma" />
      <Titulo>Criar turma</Titulo>
      <Subtitulo>Os alunos entram só com o código. Sem senha e sem login.</Subtitulo>
      <Campo rotulo="Nome da turma" icone="badge" value={nome} onChangeText={setNome} />
      <Rotulo>Ano</Rotulo>
      <View style={{ flexDirection: 'row', gap: 10 }}>
        {[1, 2, 3].map(n => (
          <Chip key={n} icone="school" texto={`${n}º ano`} ativo={ano === n} onPress={() => setAno(n)} />
        ))}
      </View>
      <Rotulo>Assunto inicial</Rotulo>
      <Caixinha>
        <Bolha icone="functions" tamanho={36} />
        <Corpo style={{ flex: 1 }}>
          {assunto.nome} · {prerequisitos.length} pré-requisitos mapeados
        </Corpo>
      </Caixinha>
      <Cartao tom={pronta ? 'destaque' : 'suave'} style={{ alignItems: 'center' }}>
        <Rotulo>{pronta ? 'Turma criada! Compartilhe o código' : 'Código que os alunos vão digitar'}</Rotulo>
        <Text style={{ fontFamily: fonte.titulo, fontSize: 44, letterSpacing: 8, color: cor.primaria }}>{codigo}</Text>
      </Cartao>
    </Tela>
  );
}

// ---------- 26 · Painel da turma ----------

export function TelaPainelTurma() {
  const c = contar('regra_sinais');
  return (
    <Tela
      rodape={
        <>
          <BotaoPrimario seta onPress={() => router.push('/professor/alunos')}>
            Lista de alunos ({alunos.length})
          </BotaoPrimario>
          <BotaoTexto azul onPress={() => router.push('/professor/atividade')}>
            + Anexar modelo de questão
          </BotaoTexto>
        </>
      }
    >
      <Topo esquerda="arrow-back" onEsquerda={voltar} centro={turmaDemo.codigo} />
      <Sobretitulo>Painel da turma</Sobretitulo>
      <Titulo>{turmaDemo.nome}</Titulo>
      <Subtitulo>
        {professora.materia} · {alunos.length} alunos · {escola.nome}
      </Subtitulo>
      <Cartao tom="destaque">
        <Etiqueta tom="erro">Atenção imediata</Etiqueta>
        <TituloCartao>
          {alertaDemo.pct}% da turma trava no sinal de −b
        </TituloCartao>
        <BotaoPrimario seta onPress={() => router.push('/professor/alerta')}>
          Abrir alerta e plano
        </BotaoPrimario>
      </Cartao>
      <View style={{ flexDirection: 'row', gap: 14 }}>
        <Cartao tom="suave" style={{ flex: 1 }}>
          <Numero valor={c.dominado} rotulo={`dominam a regra de sinais (${pct(c.dominado, alunos.length)}%)`} />
        </Cartao>
        <Cartao tom="cinza" style={{ flex: 1 }}>
          <Numero valor={c.travado} rotulo={`precisam revisar a base (${pct(c.travado, alunos.length)}%)`} />
        </Cartao>
      </View>
      <Cartao tom="suave">
        <Rotulo>Assunto da semana</Rotulo>
        <TituloCartao>{assunto.nome}</TituloCartao>
        {prerequisitos.map(p => {
          const n = contar(p.id).dominado;
          return (
            <View key={p.id} style={{ gap: 4 }}>
              <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
                <Text style={{ fontFamily: fonte.textoMedio, fontSize: 15, color: cor.texto }}>{p.nome}</Text>
                <Text style={{ fontFamily: fonte.mao, fontSize: 16, color: cor.texto2 }}>
                  {n}/{alunos.length}
                </Text>
              </View>
              <Progresso valor={n} passos={alunos.length} />
            </View>
          );
        })}
        <BotaoTexto azul onPress={() => router.push('/professor/diagnostico')}>
          Ver diagnóstico completo
        </BotaoTexto>
      </Cartao>
    </Tela>
  );
}

// ---------- 27 · Alerta da IA ----------

export function TelaAlerta() {
  const [enviado, setEnviado] = useState(false);
  return (
    <Tela
      rodape={
        <BotaoPrimario seta={!enviado} desabilitado={enviado} onPress={() => setEnviado(true)}>
          {enviado ? `Enviado a ${alertaDemo.afetados} alunos` : `Enviar reforço (${alertaDemo.afetados})`}
        </BotaoPrimario>
      }
    >
      <Topo esquerda="arrow-back" onEsquerda={voltar} centro="Alerta da IA" />
      <Sobretitulo>Diagnóstico da turma · {turmaDemo.nome}</Sobretitulo>
      <Titulo>Raiz do problema</Titulo>
      <Cartao tom="destaque">
        <Bolha icone="lightbulb-outline" />
        <TituloCartao>{alertaDemo.texto}</TituloCartao>
        <Rotulo>Raciocínio que a IA encontrou</Rotulo>
        <Caixinha>
          <Mono>t = (−5 ± 1) / 2</Mono>
          <Etiqueta tom="erro">atenção ao sinal</Etiqueta>
        </Caixinha>
        <Corpo style={{ color: cor.texto2, fontSize: 15 }}>{alertaDemo.evidencia}</Corpo>
      </Cartao>
      <Cartao tom="suave">
        <Rotulo>Ação sugerida</Rotulo>
        <TituloCartao>{alertaDemo.acao}</TituloCartao>
        <Itens itens={alertaDemo.passos} />
      </Cartao>
      <Cartao tom="cinza">
        <Rotulo>Podem ajudar em duplas</Rotulo>
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
          {alertaDemo.ajudantes.map(a => (
            <Chip key={a.id} icone="person-outline" texto={a.apelido} ativo={false} onPress={() => router.push(`/professor/aluno/${a.id}`)} />
          ))}
        </View>
      </Cartao>
    </Tela>
  );
}

// ---------- 28 · Diagnóstico por pré-requisito ----------

export function TelaDiagnosticoTurma() {
  return (
    <Tela rodape={<Abas abas={ABAS_PROFESSORA} ativa="Diagnóstico" />}>
      <Sobretitulo>
        {turmaDemo.nome} · {assunto.nome}
      </Sobretitulo>
      <Titulo>Diagnóstico da turma</Titulo>
      <Subtitulo>Os erros em funções vêm de bases de anos anteriores. Veja onde a turma está.</Subtitulo>
      {prerequisitos.map(p => {
        const c = contar(p.id);
        const st: Status = c.travado ? 'travado' : c.aprendendo ? 'aprendendo' : 'dominado';
        return (
          <Cartao key={p.id} tom={c.travado ? 'destaque' : 'suave'}>
            <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 10 }}>
              <TituloCartao>{p.nome}</TituloCartao>
              <EtiquetaStatus status={st} texto={c.travado ? 'Lacuna' : c.aprendendo ? 'Em desenvolvimento' : 'Base sólida'} />
            </View>
            <Progresso valor={c.dominado} passos={alunos.length} />
            <Corpo style={{ color: cor.texto2, fontSize: 15 }}>
              {c.dominado} de {alunos.length} dominam ({pct(c.dominado, alunos.length)}%)
              {c.travado ? ` · ${c.travado} com lacuna` : ''}
              {c.aprendendo ? ` · ${c.aprendendo} aprendendo` : ''}
            </Corpo>
          </Cartao>
        );
      })}
      <BotaoTexto azul onPress={() => router.push('/professor/alerta')}>
        Ver o alerta de {NOME_LACUNA.toLowerCase()}
      </BotaoTexto>
    </Tela>
  );
}

// ---------- 29 · Lista de alunos ----------

export function TelaAlunos() {
  const [filtro, setFiltro] = useState<'travado' | 'dominado' | 'todos'>('travado');
  const c = contar('regra_sinais');
  const lista = alunos.filter(a => filtro === 'todos' || a.status.regra_sinais === filtro);
  return (
    <Tela rodape={<Abas abas={ABAS_PROFESSORA} ativa="Alunos" />}>
      <Sobretitulo>{turmaDemo.nome}</Sobretitulo>
      <Titulo>Alunos</Titulo>
      <Subtitulo>Agrupados pela raiz da dificuldade: {NOME_LACUNA.toLowerCase()}.</Subtitulo>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
        <Chip icone="priority-high" texto={`Com lacuna (${c.travado})`} ativo={filtro === 'travado'} onPress={() => setFiltro('travado')} />
        <Chip icone="check" texto={`Dominam (${c.dominado})`} ativo={filtro === 'dominado'} onPress={() => setFiltro('dominado')} />
        <Chip icone="groups" texto={`Todos (${alunos.length})`} ativo={filtro === 'todos'} onPress={() => setFiltro('todos')} />
      </View>
      {lista.map((a, i) => (
        <Linha
          key={a.id}
          titulo={a.apelido}
          detalhe={`${a.questoesFeitas} questões · ${taxaAcerto(a)}% de acerto`}
          direita={<EtiquetaStatus status={a.status.regra_sinais} />}
          onPress={() => router.push(`/professor/aluno/${a.id}`)}
          semente={200 + i}
        />
      ))}
    </Tela>
  );
}

// ---------- 30 · Perfil do aluno ----------

export function TelaAlunoDetalhe({ id }: { id: string }) {
  const a = alunos.find(x => x.id === id);
  if (!a) {
    return (
      <Tela>
        <Topo esquerda="arrow-back" onEsquerda={voltar} />
        <Titulo>Aluno não encontrado</Titulo>
      </Tela>
    );
  }
  const st = situacao(a);
  return (
    <Tela>
      <Topo esquerda="arrow-back" onEsquerda={voltar} centro={turmaDemo.nome} />
      <Sobretitulo>Registro pedagógico</Sobretitulo>
      <Titulo>{a.apelido}</Titulo>
      <View style={{ flexDirection: 'row', gap: 14 }}>
        <Cartao tom="suave" style={{ flex: 1 }}>
          <Numero valor={a.questoesFeitas} rotulo="questões feitas" />
        </Cartao>
        <Cartao tom="suave" style={{ flex: 1 }}>
          <Numero valor={`${taxaAcerto(a)}%`} rotulo="taxa de acerto" />
        </Cartao>
      </View>
      <Cartao tom={st === 'travado' ? 'destaque' : 'cinza'}>
        <EtiquetaStatus status={st} texto={st === 'travado' ? 'Precisa revisar a base' : st === 'aprendendo' ? 'Em aprendizagem' : 'Pode ajudar colegas'} />
        <TituloCartao>
          {st === 'travado' ? `Lacuna em ${NOME_LACUNA.toLowerCase()}` : st === 'aprendendo' ? 'No caminho certo' : 'Base consolidada'}
        </TituloCartao>
        <Corpo style={{ color: cor.texto2, fontSize: 15 }}>Interesses usados nas questões: {a.gostos.join(', ')}.</Corpo>
      </Cartao>
      <Rotulo>Pré-requisitos</Rotulo>
      {prerequisitos.map((p, i) => (
        <Linha key={p.id} titulo={p.nome} detalhe={p.descricao} direita={<EtiquetaStatus status={a.status[p.id]} />} semente={300 + i} />
      ))}
    </Tela>
  );
}

// ---------- 31 · Anexar modelo de questão / criar atividade ----------

export function TelaAtividade() {
  const [coef, setCoef] = useState({ a: '1', b: '-5', c: '6' });
  const [contexto, setContexto] = useState('Altura da bola num chute');
  const [prazo, setPrazo] = useState('2 dias');
  const [aprovado, setAprovado] = useState(false);
  const [publicado, setPublicado] = useState(false);
  const n = (s: string) => Number(s.replace(',', '.').replace('−', '-'));
  const previa = previaModelo(n(coef.a), n(coef.b), n(coef.c));
  const NOMES: Record<string, string> = { sinal_menos_b: 'sinal de −b', delta_sinal: 'sinal no Δ', divide_so_raiz: 'divide só a raiz' };
  return (
    <Tela
      rodape={
        publicado ? (
          <BotaoPrimario seta onPress={() => router.replace('/professor/turma')}>
            Atividade publicada · ver turma
          </BotaoPrimario>
        ) : (
          <BotaoPrimario seta desabilitado={!previa.ok || !aprovado} onPress={() => setPublicado(true)}>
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
          {turmaDemo.nome} · {alunos.length} alunos · {assunto.nome}
        </Corpo>
      </Caixinha>
      <Rotulo>Coeficientes da equação</Rotulo>
      <Mono>ax² + bx + c = 0</Mono>
      <View style={{ flexDirection: 'row', gap: 10 }}>
        {(['a', 'b', 'c'] as const).map(k => (
          <View key={k} style={{ flex: 1 }}>
            <Campo rotulo={k} keyboardType="numbers-and-punctuation" value={coef[k]} onChangeText={t => setCoef(v => ({ ...v, [k]: t }))} />
          </View>
        ))}
      </View>
      <Campo rotulo="Contexto base" icone="edit" value={contexto} onChangeText={setContexto} />
      <Cartao tom="suave">
        <Rotulo>Prévia das alternativas</Rotulo>
        {previa.ok ? (
          <>
            <Mono>Δ = {String(previa.delta).replace('.', ',')}</Mono>
            {previa.alternativas.map((alt, i) => (
              <View key={i} style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
                <Text style={{ fontFamily: fonte.titulo, fontSize: 18, color: cor.tinta, width: 22 }}>{'ABCD'[i]}</Text>
                <Text style={{ flex: 1, fontFamily: fonte.mao, fontSize: 19, color: alt.correta ? cor.certo : cor.tinta }}>{alt.texto}</Text>
                {alt.correta ? <EtiquetaStatus status="dominado" texto="gabarito" /> : <Etiqueta tom="cinza">{NOMES[alt.lacuna!]}</Etiqueta>}
              </View>
            ))}
          </>
        ) : (
          <Corpo style={{ color: cor.erro }}>{previa.motivo}</Corpo>
        )}
      </Cartao>
      <Rotulo>Prazo</Rotulo>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
        {['2 dias', '5 dias', '1 semana'].map(p => (
          <Chip key={p} icone="event" texto={p} ativo={prazo === p} onPress={() => setPrazo(p)} />
        ))}
      </View>
      <Chip icone="verified" texto="Conferi os números e aprovo este modelo" ativo={aprovado} onPress={() => setAprovado(v => !v)} />
    </Tela>
  );
}
