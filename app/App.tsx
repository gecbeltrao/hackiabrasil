import { Inter_400Regular, Inter_500Medium, Inter_600SemiBold } from '@expo-google-fonts/inter';
import { Kalam_400Regular, Kalam_700Bold } from '@expo-google-fonts/kalam';
import { useFonts } from 'expo-font';
import { StatusBar } from 'expo-status-bar';
import { useEffect, useState } from 'react';
import { api, ErroApi, Questao, ResponderRes } from './src/api';
import {
  TelaDiagnostico,
  TelaExplicacao,
  TelaIdentificacao,
  TelaInteresses,
  TelaQuestao,
  TelaRetorno,
  TelaSuperada,
  TelaTurma,
} from './src/telas';
import { temaDe } from './src/temas';
import { BotaoPrimario, Carregando, Corpo, Tela, Titulo } from './src/ui';
import { lerSessao, salvarSessao } from './src/sessao';
import { TelaAssunto, TelaModo, TelaPartida } from './src/telas-aluno';

// Fluxo da demo (sem biblioteca de navegação: um estado diz qual tela está aberta).
// identificacao → interesses → modo ─┬─ turma → partida ─┐
//                                     └─ assunto (livre) ─┴→ questao ─┬─ acertou → retorno
//                                               └─ errou → diagnostico → explicacao → reforco → superada → questao
type Etapa =
  | 'carregando'
  | 'identificacao'
  | 'interesses'
  | 'modo'
  | 'assunto'
  | 'turma'
  | 'partida'
  | 'questao'
  | 'diagnostico'
  | 'explicacao'
  | 'reforco'
  | 'superada'
  | 'retorno';


// Quem já entrou (POST /login ou cadastro anterior) pula identificação, gostos e turma.
function contaDoAluno() {
  const s = lerSessao();
  return s.perfil === 'aluno' && s.alunoId ? s : null;
}

export default function App({ onConcluir, assunto }: { onConcluir?: () => void; assunto?: string } = {}) {
  const [fontes] = useFonts({ Inter_400Regular, Inter_500Medium, Inter_600SemiBold, Kalam_400Regular, Kalam_700Bold });

  const [conta] = useState(contaDoAluno);
  const [etapa, setEtapa] = useState<Etapa>(conta ? 'carregando' : 'identificacao');
  const [apelido, setApelido] = useState(conta?.nome ?? '');
  const [gostos, setGostos] = useState<string[]>(conta?.gostos ?? []);
  const [alunoId, setAlunoId] = useState(conta?.alunoId ?? '');
  const [email, setEmail] = useState('');
  const [carregando, setCarregando] = useState(false);
  const [erro, setErro] = useState<string | null>(null);
  const [erroTurma, setErroTurma] = useState<string | null>(null); // código errado: mostra no formulário

  const [original, setOriginal] = useState<Questao | null>(null); // questão do assunto
  const [base, setBase] = useState<Questao | null>(null); // questão de reforço
  const [diag, setDiag] = useState<ResponderRes | null>(null); // erro da questão original
  const [resultado, setResultado] = useState<{ alternativa: string; res: ResponderRes } | undefined>();
  const [chave, setChave] = useState(0); // força a questão a "zerar" ao voltar para ela

  const tema = temaDe(gostos[0]);

  async function tentar(f: () => Promise<void>) {
    setCarregando(true);
    setErro(null);
    try {
      await f();
    } catch (e) {
      console.warn(e);
      setErro(e instanceof Error ? e.message : String(e));
    } finally {
      setCarregando(false);
    }
  }

  /** Busca a questão do assunto e abre o ponto de partida (turma) ou a questão (livre). */
  const comecar = async (id: string, habilidade: string, naTurma: boolean) => {
    setEtapa('carregando'); // o Devin escreve a questão com o gosto do aluno (até ~25 s)
    const q = await api.questao({ aluno_id: id, habilidade_id: habilidade });
    setOriginal(q);
    setResultado(undefined);
    setEtapa(naTurma ? 'partida' : 'questao');
  };

  // Cadastro de verdade: POST /entrar grava o aluno no banco e ele fica logado.
  const entrar = (codigo: string, assuntoLivre?: string) =>
    tentar(async () => {
      setErroTurma(null);
      let a;
      try {
        a = await api.entrar({ codigo_turma: codigo, apelido, gostos, login: email || undefined });
      } catch (e) {
        // 404 só vem de código de turma que não existe; o resto vai para a tela de erro.
        if (e instanceof ErroApi && e.status === 404) {
          setErroTurma(e.message);
          return;
        }
        throw e;
      }
      setAlunoId(a.aluno_id);
      salvarSessao({
        perfil: 'aluno', alunoId: a.aluno_id, professorId: null, nome: apelido, gostos,
        turmaId: a.turma_id, assunto: a.assunto, turmaAtual: null,
      });
      await comecar(a.aluno_id, a.assunto ?? assuntoLivre ?? 'funcao_2grau', !!a.turma_id);
    });

  useEffect(() => {
    if (conta) tentar(() => comecar(conta.alunoId!, assunto ?? conta.assunto ?? 'funcao_2grau', !!conta.turmaId && !assunto));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const responderOriginal = (alternativa: string, rascunho: string, analiseId?: string) =>
    tentar(async () => {
      const res = await api.responder({
        aluno_id: alunoId,
        questao_id: original!.questao_id,
        alternativa_id: alternativa,
        resolucao: rascunho || undefined,
        analise_id: analiseId,
      });
      setResultado({ alternativa, res });
      if (res.correta) {
        setEtapa('retorno');
      } else {
        setDiag(res);
        setEtapa('diagnostico');
      }
    });

  const praticar = () =>
    tentar(async () => {
      const p = diag!.proximo;
      const habilidade = p.tipo === 'questao_base' ? p.habilidade_id : diag!.habilidade_base!;
      setBase(await api.questao({ aluno_id: alunoId, habilidade_id: habilidade }));
      setResultado(undefined);
      setEtapa('reforco');
    });

  const responderBase = (alternativa: string) =>
    tentar(async () => {
      const res = await api.responder({ aluno_id: alunoId, questao_id: base!.questao_id, alternativa_id: alternativa });
      setResultado({ alternativa, res });
    });

  const voltarOriginal = () =>
    tentar(async () => {
      const p = resultado?.res.proximo;
      // A questão original já está guardada; o backend volta para ela pelo id.
      if (p?.tipo === 'voltar' && p.questao_id !== original!.questao_id) console.warn('voltar para outra questão', p.questao_id);
      setResultado(undefined);
      setChave((k) => k + 1);
      setEtapa('questao');
    });

  const recomecar = () => {
    setResultado(undefined);
    setDiag(null);
    setBase(null);
    setChave((k) => k + 1);
    setEtapa('questao');
  };

  if (!fontes) return <Carregando texto="Carregando…" />;
  if (erro)
    return (
      <Tela
        rodape={
          <BotaoPrimario
            onPress={() => {
              setErro(null);
              if (etapa === 'carregando') onConcluir?.();
            }}
          >
            {etapa === 'carregando' && onConcluir ? 'Voltar' : 'Tentar de novo'}
          </BotaoPrimario>
        }
      >
        <Titulo>Ops, algo deu errado</Titulo>
        <Corpo>{erro}</Corpo>
      </Tela>
    );

  if (etapa === 'carregando')
    return <Carregando texto={`A IA está escrevendo sua questão com ${tema.nome.toLowerCase()}…`} />;

  const tela = (() => {
    switch (etapa) {
      case 'identificacao':
        return (
          <TelaIdentificacao
            inicial={apelido}
            emailInicial={email}
            onContinuar={(a, e) => {
              setApelido(a);
              setEmail(e);
              setEtapa('interesses');
            }}
          />
        );
      case 'interesses':
        return (
          <TelaInteresses
            inicial={gostos}
            onVoltar={() => setEtapa('identificacao')}
            onSalvar={(g) => {
              setGostos(g);
              setEtapa('modo');
            }}
          />
        );
      case 'modo':
        return <TelaModo onVoltar={() => setEtapa('interesses')} onTurma={() => setEtapa('turma')} onLivre={() => setEtapa('assunto')} />;
      case 'assunto':
        return <TelaAssunto onVoltar={() => setEtapa('modo')} onComecar={(id) => entrar('', id)} carregando={carregando} />;
      case 'turma':
        return (
          <TelaTurma
            onVoltar={() => {
              setErroTurma(null);
              setEtapa('modo');
            }}
            onEntrar={entrar}
            carregando={carregando}
            erro={erroTurma}
            onEditar={() => setErroTurma(null)}
          />
        );
      case 'partida':
        return <TelaPartida tema={tema.nome} alunoId={alunoId} onComecar={() => setEtapa('questao')} />;
      case 'questao':
        return (
          <TelaQuestao
            key={`q${chave}`}
            questao={original!}
            apelido={apelido}
            tema={tema}
            onFechar={() => (conta && onConcluir ? onConcluir() : setEtapa('turma'))}
            onResponder={responderOriginal}
            alunoId={alunoId}
            carregando={carregando}
          />
        );
      case 'diagnostico':
        return <TelaDiagnostico res={diag!} onExplicacao={() => setEtapa('explicacao')} onRefazer={recomecar} />;
      case 'explicacao':
        return (
          <TelaExplicacao
            res={diag!}
            expressao={original?.expressao}
            tema={tema}
            onVoltar={() => setEtapa('diagnostico')}
            onPraticar={praticar}
            carregando={carregando}
          />
        );
      case 'reforco':
        return (
          <TelaQuestao
            key={`b${chave}`}
            reforco
            questao={base!}
            apelido={apelido}
            tema={tema}
            onFechar={() => setEtapa('explicacao')}
            onResponder={(a) => responderBase(a)}
            resultado={resultado}
            onAvancar={() => setEtapa('superada')}
            carregando={carregando}
          />
        );
      case 'superada':
        return (
          <TelaSuperada base={diag?.habilidade_base} formula={diag?.explicacao?.formula} onVoltar={voltarOriginal} />
        );
      case 'retorno':
        return (
          <TelaRetorno
            questao={original!}
            res={resultado!.res}
            alternativa={resultado!.alternativa}
            apelido={apelido}
            tema={tema}
            onFechar={() => {
              if (onConcluir) return onConcluir();
              setApelido('');
              setGostos([]);
              setEtapa('identificacao');
            }}
          />
        );
    }
  })();

  return (
    <>
      {tela}
      <StatusBar style="dark" />
    </>
  );
}
