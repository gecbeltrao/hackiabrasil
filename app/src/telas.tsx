import { MaterialIcons } from '@expo/vector-icons';
import { useEffect, useState } from 'react';
import { AccessibilityInfo, Pressable, Text, View } from 'react-native';
import { exibirExpressao, Questao, ResponderRes } from './api';
import { montarRoteiro, Parabola, QuadroErro, RetaInversao, Roteiro } from './desenhos';
import { FotoResolucao } from './foto';
import { Tema, TEMAS } from './temas';
import { cor, fonte } from './theme';
import {
  Alternativa,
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
  Mono,
  Progresso,
  Rotulo,
  Sobretitulo,
  Subtitulo,
  Tela,
  Titulo,
  Topo,
} from './ui';

// ---------- 03 · Identificação (só apelido: guardamos o mínimo) ----------

export function TelaIdentificacao({
  inicial = '',
  emailInicial = '',
  onContinuar,
}: {
  inicial?: string;
  emailInicial?: string;
  onContinuar: (apelido: string, email: string) => void;
}) {
  const [apelido, setApelido] = useState(inicial);
  const [email, setEmail] = useState(emailInicial);
  const emailOk = !email.trim() || /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.trim());
  const ok = apelido.trim().length > 0 && emailOk;
  return (
    <Tela rodape={<BotaoPrimario seta desabilitado={!ok} onPress={() => onContinuar(apelido.trim(), email.trim())}>Continuar</BotaoPrimario>}>
      <Progresso valor={1} passos={4} />
      <Etiqueta tom="cinza">● Personalização</Etiqueta>
      <Titulo>Quem é você?</Titulo>
      <Subtitulo>Como você quer ser chamado nas atividades?</Subtitulo>
      <Campo rotulo="Seu nome ou apelido" icone="badge" placeholder="Ex.: Ana" value={apelido} onChangeText={setApelido} maxLength={40} autoFocus />
      <Campo
        rotulo="E-mail (opcional, para entrar de novo depois)"
        icone="mail-outline"
        placeholder="voce@email.com"
        value={email}
        onChangeText={setEmail}
        autoCapitalize="none"
        keyboardType="email-address"
      />
      {!emailOk ? <Corpo style={{ color: cor.erro, fontSize: 15 }}>Confira o e-mail.</Corpo> : null}
      <Cartao tom="suave">
        <View style={{ flexDirection: 'row', gap: 16 }}>
          <Bolha icone="verified-user" tamanho={44} />
          <View style={{ flex: 1, gap: 4 }}>
            <Text style={{ fontFamily: fonte.tituloMedio, fontSize: 17, color: cor.texto }}>Seus dados estão protegidos</Text>
            <Corpo style={{ color: cor.texto2, fontSize: 15 }}>
              Guardamos só o apelido, o e-mail (se você informar), seus gostos e as questões que você fez.
            </Corpo>
          </View>
        </View>
      </Cartao>
    </Tela>
  );
}

// ---------- 04 · Interesses ----------


export function TelaInteresses({
  inicial = [],
  onVoltar,
  onSalvar,
}: {
  inicial?: string[];
  onVoltar: () => void;
  onSalvar: (gostos: string[]) => void;
}) {
  const [sel, setSel] = useState<string[]>(inicial);
  const alternar = (id: string) =>
    setSel((s) => (s.includes(id) ? s.filter((x) => x !== id) : s.length < 3 ? [...s, id] : s));
  return (
    <Tela
      rodape={
        <BotaoPrimario seta desabilitado={sel.length === 0} onPress={() => onSalvar(sel)}>
          Salvar preferências
        </BotaoPrimario>
      }
    >
      <Topo esquerda="arrow-back" onEsquerda={onVoltar} />
      <Progresso valor={2} passos={4} />
      <Titulo>O que você curte no seu dia a dia?</Titulo>
      <Subtitulo>A IA usa seus temas favoritos para criar questões e explicações que fazem sentido para você.</Subtitulo>
      <Cartao tom="destaque">
        <View style={{ flexDirection: 'row', gap: 16 }}>
          <Bolha icone="explore" tamanho={48} />
          <View style={{ flex: 1, gap: 4 }}>
            <Text style={{ fontFamily: fonte.tituloMedio, fontSize: 18, color: cor.texto }}>Pedagogia da realidade</Text>
            <Corpo style={{ color: cor.texto2, fontSize: 15 }}>
              Aprender matemática pela física do futebol ou pelo ritmo de uma música é muito mais intuitivo.
            </Corpo>
          </View>
        </View>
      </Cartao>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
        <Rotulo>Selecione até 3 universos</Rotulo>
        {sel.length > 0 ? (
          <Pressable onPress={() => setSel([])} accessibilityRole="button" hitSlop={8}>
            <Text style={{ fontFamily: fonte.textoForte, fontSize: 13, color: cor.primaria }}>Limpar seleção</Text>
          </Pressable>
        ) : null}
      </View>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
        {TEMAS.map((i) => (
          <Chip key={i.id} icone={i.icone} texto={i.rotulo} ativo={sel.includes(i.id)} onPress={() => alternar(i.id)} />
        ))}
      </View>
      <Subtitulo centro>
        {sel.length} {sel.length === 1 ? 'interesse selecionado' : 'interesses selecionados'}
      </Subtitulo>
    </Tela>
  );
}

// ---------- 06 · Código da turma ----------

export function TelaTurma({
  onVoltar,
  onEntrar,
  carregando,
  erro,
  onEditar,
}: {
  onVoltar: () => void;
  onEntrar: (codigo: string) => void;
  carregando: boolean;
  erro?: string | null;
  onEditar?: () => void;
}) {
  const [codigo, setCodigo] = useState('');
  return (
    <Tela
      rodape={
        <>
          <BotaoPrimario seta carregando={carregando} desabilitado={codigo.trim().length < 4} onPress={() => onEntrar(codigo)}>
            Entrar na turma
          </BotaoPrimario>
          <BotaoTexto azul onPress={() => onEntrar('')}>
            Não tem código? Estude no modo livre
          </BotaoTexto>
        </>
      }
    >
      <Topo esquerda="arrow-back" onEsquerda={onVoltar} />
      <Progresso valor={4} passos={4} />
      <Etiqueta tom="cinza">Entrar na turma</Etiqueta>
      <Titulo>Código da turma</Titulo>
      <Subtitulo>Digite o código fornecido pela sua professora de matemática.</Subtitulo>
      <Cartao tom="cinza">
        <Campo
          rotulo="Código"
          placeholder="MAT10A"
          autoCapitalize="characters"
          value={codigo}
          onChangeText={(t) => {
            setCodigo(t.toUpperCase());
            onEditar?.();
          }}
        />
        {erro ? <Corpo style={{ color: cor.erro, fontSize: 15 }}>{erro}</Corpo> : null}
      </Cartao>
      <Cartao tom="suave">
        <View style={{ flexDirection: 'row', gap: 16 }}>
          <MaterialIcons name="lightbulb-outline" size={26} color={cor.primaria} />
          <View style={{ flex: 1, gap: 4 }}>
            <Text style={{ fontFamily: fonte.tituloMedio, fontSize: 17, color: cor.texto }}>Ambiente adaptativo</Text>
            <Corpo style={{ color: cor.texto2, fontSize: 15 }}>
              Na turma, você estuda o assunto que a professora definiu, e ela vê onde a turma precisa de ajuda.
            </Corpo>
          </View>
        </View>
      </Cartao>
    </Tela>
  );
}

// ---------- 12 / 15 · Questão (original e reforço) ----------

export function TelaQuestao({
  questao,
  reforco,
  apelido,
  tema,
  onFechar,
  onResponder,
  resultado,
  onAvancar,
  carregando,
  alunoId,
}: {
  questao: Questao;
  reforco?: boolean;
  apelido: string;
  tema: Tema;
  onFechar: () => void;
  onResponder: (alternativa: string, rascunho: string, analiseId?: string) => void;
  resultado?: { alternativa: string; res: ResponderRes };
  onAvancar?: () => void;
  carregando: boolean;
  alunoId?: string; // habilita a foto da resolução
}) {
  const [sel, setSel] = useState<string | null>(null);
  const [rascunho, setRascunho] = useState('');
  const [analiseId, setAnaliseId] = useState<string | undefined>();
  const certa = resultado?.res.correta && resultado.alternativa === sel;
  const errada = resultado && !resultado.res.correta && resultado.alternativa === sel;

  const feedback =
    reforco && resultado && resultado.alternativa === sel ? (
      <Cartao tom={certa ? 'destaque' : 'branco'} style={{ flexDirection: 'row', alignItems: 'center', gap: 14, padding: 14, marginBottom: 10 }}>
        <Bolha icone={certa ? 'check' : 'refresh'} tamanho={36} />
        <Corpo style={{ flex: 1 }}>
          {certa ? 'Correto! ' + (resultado.res.resolucao?.[1] ?? '') : 'Ainda não. ' + (DICAS[questao.habilidade_id] ?? 'Tente de novo.')}
        </Corpo>
      </Cartao>
    ) : null;

  const botao =
    reforco && certa ? (
      <BotaoPrimario seta onPress={onAvancar!}>
        Confirmar e avançar
      </BotaoPrimario>
    ) : (
      <BotaoPrimario carregando={carregando} desabilitado={!sel || !!errada} onPress={() => onResponder(sel!, rascunho, analiseId)}>
        {reforco ? 'Confirmar' : 'Verificar resposta'}
      </BotaoPrimario>
    );
  // no reforço, o feedback fica no rodapé, acima do botão: aparece sem rolar
  const rodape = (
    <>
      {feedback}
      {botao}
    </>
  );

  return (
    <Tela rodape={rodape}>
      <Topo
        esquerda="close"
        onEsquerda={onFechar}
        centro={reforco ? <Etiqueta tom="branco">● Reforço rápido · 1 min</Etiqueta> : (questao.titulo ?? 'Questão')}
      />
      <Progresso valor={reforco ? 0.55 : 0.2} />
      {reforco ? null : <Sobretitulo>Personalizada · {tema.nome}</Sobretitulo>}
      <Titulo>{questao.titulo ?? 'Questão'}</Titulo>

      <Cartao tom="destaque">
        <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' }}>
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
            <Bolha icone={reforco ? 'help-outline' : tema.icone} tamanho={48} />
            {reforco ? <Rotulo>Fixação de conceito</Rotulo> : null}
          </View>
        </View>
        {reforco ? (
          <>
            <Text style={{ fontFamily: fonte.tituloMedio, fontSize: 22, color: cor.texto }}>{questao.enunciado}</Text>
            {questao.expressao ? (
              <Caixinha>
                <Mono grande>{exibirExpressao(questao)}</Mono>
              </Caixinha>
            ) : null}
          </>
        ) : (
          <>
            <Text style={{ fontFamily: fonte.tituloMedio, fontSize: 24, color: cor.texto }}>{exibirExpressao(questao)}</Text>
            <Corpo>{questao.enunciado}</Corpo>
          </>
        )}
      </Cartao>

      {(!reforco && questao.habilidade_id === 'funcao_2grau') || (reforco && questao.habilidade_id === 'regra_sinais') ? (
        <Cartao tom="suave" style={{ alignItems: 'center' }}>
          <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignSelf: 'stretch' }}>
            <Text style={{ fontFamily: fonte.texto, color: cor.texto2 }}>
              {reforco ? 'Inversão de sinal na reta' : 'Curva da trajetória'}
            </Text>
            {reforco ? <Text style={{ fontFamily: fonte.textoMedio, color: cor.texto }}>Oposto do oposto</Text> : null}
          </View>
          {reforco ? <RetaInversao largura={300} /> : <Parabola largura={300} />}
        </Cartao>
      ) : null}

      <View style={{ gap: 12 }}>
        {questao.alternativas.map((a) => (
          <Alternativa
            key={a.id}
            letra={a.id}
            texto={a.texto}
            selecionada={sel === a.id}
            estado={sel === a.id ? (certa ? 'certa' : errada ? 'errada' : undefined) : undefined}
            onPress={() => !certa && setSel(a.id)}
          />
        ))}
      </View>

      {!reforco && alunoId ? <FotoResolucao alunoId={alunoId} questaoId={questao.questao_id} onAnalise={setAnaliseId} /> : null}

      {reforco ? null : (
        <Cartao tom="suave" style={{ gap: 8 }}>
          <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
            <Text style={{ fontFamily: fonte.textoMedio, fontSize: 15, color: cor.texto }}>Rascunho de {apelido}</Text>
            <Text style={{ fontFamily: fonte.texto, fontSize: 13, color: cor.texto2 }}>opcional</Text>
          </View>
          <Campo rotulo="" placeholder="Mostre como você resolveu…" multiline value={rascunho} onChangeText={setRascunho} />
        </Cartao>
      )}
    </Tela>
  );
}

// ---------- 13 · Diagnóstico ----------

export function TelaDiagnostico({
  res,
  onExplicacao,
  onRefazer,
}: {
  res: ResponderRes;
  onExplicacao: () => void;
  onRefazer: () => void;
}) {
  const e = res.explicacao!;
  return (
    <Tela
      rodape={
        <>
          <BotaoPrimario onPress={onExplicacao}>Ver explicação na lousa</BotaoPrimario>
          <BotaoTexto onPress={onRefazer}>Tentar refazer a questão</BotaoTexto>
        </>
      }
    >
      <Topo esquerda="close" onEsquerda={onRefazer} centro="Diagnóstico" />
      <Titulo>Identificamos o ponto de atenção</Titulo>
      <Cartao tom="destaque" style={{ gap: 18 }}>
        <Bolha icone="lightbulb-outline" />
        <Corpo style={{ fontSize: 18, lineHeight: 28 }}>{e.diagnostico}</Corpo>
      </Cartao>
      <Cartao tom="suave">
        {e.calculo ? (
          <>
            <Rotulo>O que você calculou</Rotulo>
            <Caixinha>
              <Mono>{e.calculo}</Mono>
              <Etiqueta tom="erro">{res.lacuna === 'divide_so_raiz' ? 'atenção à divisão' : 'atenção ao sinal'}</Etiqueta>
            </Caixinha>
          </>
        ) : null}
        <Rotulo>Como a regra funciona</Rotulo>
        <Caixinha>
          <Mono>{e.formula}</Mono>
        </Caixinha>
      </Cartao>
      <Cartao tom="cinza" style={{ flexDirection: 'row', alignItems: 'center', gap: 16, padding: 18 }}>
        <Bolha icone="schedule" tamanho={40} />
        <Corpo style={{ flex: 1 }}>Pré-requisito: {nomeHabilidade(res.habilidade_base)} (3 min)</Corpo>
      </Cartao>
    </Tela>
  );
}

// ---------- 14 · Explicação visual ----------

function Cabeca({ icone, n, titulo }: { icone: Icone; n: number; titulo: string }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 16 }}>
      <Bolha icone={icone} tamanho={48} />
      <View style={{ flex: 1 }}>
        <Rotulo>Card {n}</Rotulo>
        <Text style={{ fontFamily: fonte.tituloMedio, fontSize: 19, color: cor.texto }}>{titulo}</Text>
      </View>
    </View>
  );
}

export function TelaExplicacao({
  res,
  expressao,
  tema,
  onVoltar,
  onPraticar,
  carregando,
}: {
  res: ResponderRes;
  expressao?: string; // expressão da questão errada, para saber se o quadro vale
  tema: Tema;
  onVoltar: () => void;
  onPraticar: () => void;
  carregando: boolean;
}) {
  const e = res.explicacao!;
  // Quadro calculado da equação; sem lacuna ou equação reconhecida, fica a fórmula em texto.
  const roteiro = res.lacuna ? montarRoteiro(res.lacuna, expressao) : null;
  return (
    <Tela
      rodape={
        <BotaoPrimario carregando={carregando} onPress={onPraticar}>
          Praticar com 1 exercício rápido
        </BotaoPrimario>
      }
    >
      <Topo esquerda="arrow-back" onEsquerda={onVoltar} centro={<Etiqueta tom="cinza">Explicação</Etiqueta>} />
      <Titulo>{tituloLacuna(res.lacuna)}</Titulo>
      <Cartao tom="destaque">
        <Cabeca icone="functions" n={1} titulo="A regra da fórmula" />
        <Text style={{ fontFamily: fonte.tituloMedio, fontSize: 24, textAlign: 'center', color: cor.texto }}>
          x = (−b ± √Δ) / 2a
        </Text>
        <Corpo style={{ textAlign: 'center' }}>{e.teoria}</Corpo>
      </Cartao>
      {roteiro || e.formula ? (
        <Cartao tom="suave">
          <Cabeca icone="swap-horiz" n={2} titulo="Substituindo o valor real" />
          {roteiro ? (
            <QuadroAnimado key={res.lacuna} roteiro={roteiro} />
          ) : (
            <Text style={{ fontFamily: fonte.titulo, fontSize: 22, textAlign: 'center', color: cor.texto }}>
              {e.formula}
            </Text>
          )}
        </Cartao>
      ) : null}
      <Cartao tom="cinza">
        <Cabeca icone={tema.icone} n={3} titulo={`Em ${tema.nome.toLowerCase()}`} />
        <Corpo>{e.exemplo}</Corpo>
      </Cartao>
    </Tela>
  );
}

// Quadro que se desenha sozinho, uma etapa a cada ~1 s; "ver de novo" recomeça.
const ETAPAS_QUADRO = 4;
function QuadroAnimado({ roteiro }: { roteiro: Roteiro }) {
  const [etapa, setEtapa] = useState(0);
  const [largura, setLargura] = useState(0);
  // Quem pediu menos movimento vê o quadro já pronto.
  useEffect(() => {
    let ativo = true;
    AccessibilityInfo.isReduceMotionEnabled()
      .then((reduzir) => ativo && reduzir && setEtapa(ETAPAS_QUADRO))
      .catch(() => {});
    return () => {
      ativo = false;
    };
  }, []);
  useEffect(() => {
    if (etapa >= ETAPAS_QUADRO) return;
    const t = setTimeout(() => setEtapa((e) => e + 1), etapa === 0 ? 400 : 1100);
    return () => clearTimeout(t);
  }, [etapa]);
  return (
    <View
      style={{ width: '100%', alignItems: 'center', gap: 4 }}
      onLayout={(e) => setLargura(Math.min(300, e.nativeEvent.layout.width))}
    >
      <View accessible accessibilityRole="image" accessibilityLabel={roteiro.resumo}>
        <View aria-hidden accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
          {largura > 0 ? (
            <QuadroErro roteiro={roteiro} etapa={etapa} largura={largura} />
          ) : (
            <View style={{ width: 300, maxWidth: '100%', aspectRatio: 360 / 250 }} />
          )}
        </View>
      </View>
      {etapa >= ETAPAS_QUADRO ? (
        <Pressable
          onPress={() => setEtapa(0)}
          accessibilityRole="button"
          accessibilityLabel="Ver a explicação animada de novo"
          hitSlop={8}
        >
          <Text style={{ fontFamily: fonte.textoForte, fontSize: 13, color: cor.primaria }}>↻ ver de novo</Text>
        </Pressable>
      ) : (
        <View style={{ height: 18 }} />
      )}
    </View>
  );
}

// ---------- 16 · Dificuldade superada ----------

export function TelaSuperada({
  base,
  formula,
  onVoltar,
}: {
  base?: string;
  formula?: string;
  onVoltar: () => void;
}) {
  const nome = nomeHabilidade(base);
  const passos = [
    ['1. Questão original', 'Ponto de partida do diagnóstico', ''],
    [`2. Ajuste em ${nome.toLowerCase()}`, DICAS[base ?? ''] ?? 'Base revisada', formula ?? ''],
    ['3. Pré-requisito consolidado', 'Pronto para avançar com clareza', ''],
  ];
  return (
    <Tela rodape={<BotaoPrimario seta onPress={onVoltar}>Voltar à questão</BotaoPrimario>}>
      <View style={{ alignItems: 'center', gap: 16, marginTop: 24 }}>
        <View style={{ width: 96, height: 96, borderRadius: 48, backgroundColor: cor.destaque, alignItems: 'center', justifyContent: 'center' }}>
          <MaterialIcons name="military-tech" size={48} color={cor.tinta} />
        </View>
        <Titulo centro>Dificuldade superada</Titulo>
        <Subtitulo centro>Pré-requisito revisado: {nome}</Subtitulo>
      </View>
      <Cartao tom="destaque" style={{ gap: 0 }}>
        {passos.map(([t, d, f], i) => (
          <View key={i} style={{ flexDirection: 'row', gap: 16 }}>
            <View style={{ alignItems: 'center' }}>
              <View style={{ width: 18, height: 18, borderRadius: 9, backgroundColor: cor.tinta, marginTop: 4 }} />
              {i < passos.length - 1 ? <View style={{ width: 2, flex: 1, backgroundColor: cor.texto2, opacity: 0.4 }} /> : null}
            </View>
            <View style={{ flex: 1, paddingBottom: i < passos.length - 1 ? 22 : 0 }}>
              <Text style={{ fontFamily: fonte.textoMedio, fontSize: 17, color: cor.texto }}>{t}</Text>
              {f ? (
                <Text style={{ fontFamily: fonte.mono, fontSize: 17, color: cor.primaria }}>
                  {f}
                </Text>
              ) : null}
              <Text style={{ fontFamily: fonte.texto, fontSize: 15, color: cor.texto2 }}>{d}</Text>
            </View>
          </View>
        ))}
      </Cartao>
      <Cartao tom="suave" style={{ flexDirection: 'row' }}>
        <View style={{ flex: 1, gap: 6 }}>
          <Rotulo>Tempo</Rotulo>
          <Text style={{ fontFamily: fonte.tituloMedio, fontSize: 18, color: cor.texto }}>3 min</Text>
        </View>
        <View style={{ flex: 1, gap: 6 }}>
          <Rotulo>Status</Rotulo>
          <Text style={{ fontFamily: fonte.tituloMedio, fontSize: 18, color: cor.texto }}>Pré-requisito liberado</Text>
        </View>
      </Cartao>
      <View style={{ alignItems: 'center', gap: 4, marginTop: 8 }}>
        <Text style={{ fontFamily: fonte.texto, fontSize: 15, color: cor.texto2, textAlign: 'center' }}>
          “Ensinar não é transferir conhecimento, mas criar as possibilidades para a sua produção.”
        </Text>
        <Text style={{ fontFamily: fonte.texto, fontSize: 14, color: cor.texto2 }}>— Paulo Freire</Text>
      </View>
    </Tela>
  );
}

// ---------- 17 · Retorno à questão original (acertou) ----------

export function TelaRetorno({
  questao,
  res,
  apelido,
  alternativa,
  tema,
  onFechar,
}: {
  questao: Questao;
  res: ResponderRes;
  apelido: string;
  alternativa: string;
  tema: Tema;
  onFechar: () => void;
}) {
  const certa = questao.alternativas.find((a) => a.id === alternativa)?.texto;
  return (
    <Tela rodape={<BotaoPrimario seta onPress={onFechar}>Concluir</BotaoPrimario>}>
      <Topo esquerda="close" onEsquerda={onFechar} centro="Questão concluída" />
      <Progresso valor={1} />
      <Sobretitulo>Personalizada · {tema.nome}</Sobretitulo>
      <Titulo>{questao.titulo ?? 'Questão'}</Titulo>
      <Text style={{ fontFamily: fonte.texto, fontSize: 16, color: cor.texto2, marginTop: -12 }}>{exibirExpressao(questao)}</Text>
      <Cartao tom="destaque" style={{ flexDirection: 'row', alignItems: 'center', gap: 18 }}>
        <Bolha icone="check" tamanho={60} />
        <View style={{ flex: 1 }}>
          <Text style={{ fontFamily: fonte.tituloMedio, fontSize: 21, color: cor.texto }}>Resposta correta!</Text>
          <Corpo style={{ color: cor.texto2 }}>Instantes {certa?.replace(/\s+/g, ' ')}</Corpo>
        </View>
      </Cartao>
      {res.resolucao ? (
        <Cartao tom="suave">
          <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
            <Text style={{ fontFamily: fonte.textoMedio, fontSize: 17, color: cor.texto }}>Resolução de {apelido}</Text>
            <Etiqueta>Etapa validada</Etiqueta>
          </View>
          {res.resolucao.map((p, i) => (
            <Caixinha key={i}>
              <Text style={{ fontFamily: fonte.textoForte, color: cor.primaria, width: 18 }}>{i + 1}</Text>
              <Text style={{ fontFamily: fonte.texto, fontSize: 16, color: cor.texto, flex: 1 }}>{p}</Text>
            </Caixinha>
          ))}
        </Cartao>
      ) : null}
      {questao.fechamento ? (
        <Cartao tom="cinza" style={{ flexDirection: 'row', alignItems: 'center', gap: 16, padding: 18 }}>
          <Bolha icone={tema.icone} tamanho={44} />
          <Corpo style={{ flex: 1 }}>{questao.fechamento}</Corpo>
        </Cartao>
      ) : null}
    </Tela>
  );
}

// ---------- helpers ----------

const DICAS: Record<string, string> = {
  regra_sinais: 'O oposto de um negativo é positivo.',
  fracoes: 'O denominador divide o numerador inteiro.',
};

function nomeHabilidade(id?: string) {
  return (
    { regra_sinais: 'Regra de sinais', potencias: 'Potências', fracoes: 'Frações', funcao_2grau: 'Função do 2º grau' }[
      id ?? ''
    ] ?? 'Pré-requisito'
  );
}

function tituloLacuna(l?: string) {
  return (
    {
      sinal_menos_b: 'Por que o sinal inverte?',
      delta_sinal: 'De onde vem o sinal no Δ?',
      divide_so_raiz: 'O que o 2a divide?',
    }[l ?? ''] ?? 'Entendendo o erro'
  );
}
