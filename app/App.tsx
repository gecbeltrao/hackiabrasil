import { Inter_400Regular, Inter_500Medium, Inter_600SemiBold } from '@expo-google-fonts/inter';
import { Kalam_400Regular, Kalam_700Bold } from '@expo-google-fonts/kalam';
import { useFonts } from 'expo-font';
import { StatusBar } from 'expo-status-bar';
import { useState } from 'react';
import { api, buscarQuestao, ErroApi, Questao, ResponderRes } from './src/api';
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
import { salvarSessao } from './src/sessao';
import { TelaAssunto, TelaModo, TelaPartida } from './src/telas-aluno';

// Fluxo da demo (sem biblioteca de navegação: um estado diz qual tela está aberta).
// identificacao → interesses → modo ─┬─ turma → partida ─┐
//                                     └─ assunto (livre) ─┴→ questao ─┬─ acertou → retorno
//                                               └─ errou → diagnostico → explicacao → reforco → superada → questao
type Etapa =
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


export default function App({ onConcluir }: { onConcluir?: () => void } = {}) {
  const [fontes] = useFonts({ Inter_400Regular, Inter_500Medium, Inter_600SemiBold, Kalam_400Regular, Kalam_700Bold });

  const [etapa, setEtapa] = useState<Etapa>('identificacao');
  const [apelido, setApelido] = useState('');
  const [gostos, setGostos] = useState<string[]>([]);
  const [alunoId, setAlunoId] = useState('');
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
      setErro(String(e));
    } finally {
      setCarregando(false);
    }
  }

  const entrar = (codigo: string) =>
    tentar(async () => {
      setErroTurma(null);
      let a;
      try {
        a = await api.entrar({ codigo_turma: codigo, apelido, gostos });
      } catch (e) {
        // 404 só vem de código de turma que não existe; o resto vai para a tela de erro.
        if (e instanceof ErroApi && e.status === 404) {
          setErroTurma(e.detalhe ?? 'Turma não encontrada. Confira o código com a professora.');
          return;
        }
        throw e;
      }
      setAlunoId(a.aluno_id);
      salvarSessao({ apelido, gostos, turma: a.turma_id });
      // modo livre ainda não tem escolha de assunto na demo: cai em função do 2º grau
      const q = await api.questao({ aluno_id: a.aluno_id, habilidade_id: a.assunto ?? 'funcao_2grau' });
      setOriginal(q);
      setResultado(undefined);
      setEtapa(a.turma_id ? 'partida' : 'questao');
    });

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
      const id = p?.tipo === 'voltar' ? p.questao_id : original!.questao_id;
      const q = id === original!.questao_id ? original! : ((await buscarQuestao(id)) ?? original!);
      setOriginal(q);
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
      <Tela rodape={<BotaoPrimario onPress={() => setErro(null)}>Tentar de novo</BotaoPrimario>}>
        <Titulo>Ops, algo deu errado</Titulo>
        <Corpo>Não conseguimos falar com o servidor agora. Confira a internet e tente de novo.</Corpo>
      </Tela>
    );

  const tela = (() => {
    switch (etapa) {
      case 'identificacao':
        return (
          <TelaIdentificacao
            inicial={apelido}
            onContinuar={(a) => {
              setApelido(a);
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
        return <TelaAssunto onVoltar={() => setEtapa('modo')} onComecar={() => entrar('')} carregando={carregando} />;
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
        return <TelaPartida tema={tema.nome} onComecar={() => setEtapa('questao')} />;
      case 'questao':
        return (
          <TelaQuestao
            key={`q${chave}`}
            questao={original!}
            apelido={apelido}
            tema={tema}
            onFechar={() => setEtapa('turma')}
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
