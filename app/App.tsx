import { Inter_400Regular, Inter_500Medium, Inter_600SemiBold } from '@expo-google-fonts/inter';
import { Manrope_600SemiBold, Manrope_700Bold } from '@expo-google-fonts/manrope';
import { useFonts } from 'expo-font';
import { StatusBar } from 'expo-status-bar';
import { useState } from 'react';
import { api, buscarQuestao, Questao, ResponderRes } from './src/api';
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
import { Carregando } from './src/ui';

// Fluxo da demo (sem biblioteca de navegação: um estado diz qual tela está aberta).
// identificacao → interesses → turma → questao ─┬─ acertou → retorno
//                                               └─ errou → diagnostico → explicacao → reforco → superada → questao
type Etapa =
  | 'identificacao'
  | 'interesses'
  | 'turma'
  | 'questao'
  | 'diagnostico'
  | 'explicacao'
  | 'reforco'
  | 'superada'
  | 'retorno';

const TEMAS: Record<string, string> = {
  futebol: 'Futebol',
  musica: 'Música',
  games: 'Videogames',
  skate: 'Skate',
  cinema: 'Cinema',
  tecnologia: 'Tecnologia',
  arte: 'Arte',
};

export default function App() {
  const [fontes] = useFonts({ Inter_400Regular, Inter_500Medium, Inter_600SemiBold, Manrope_600SemiBold, Manrope_700Bold });

  const [etapa, setEtapa] = useState<Etapa>('identificacao');
  const [apelido, setApelido] = useState('');
  const [gostos, setGostos] = useState<string[]>([]);
  const [alunoId, setAlunoId] = useState('');
  const [carregando, setCarregando] = useState(false);
  const [erro, setErro] = useState<string | null>(null);

  const [original, setOriginal] = useState<Questao | null>(null); // questão do assunto
  const [base, setBase] = useState<Questao | null>(null); // questão de reforço
  const [diag, setDiag] = useState<ResponderRes | null>(null); // erro da questão original
  const [resultado, setResultado] = useState<{ alternativa: string; res: ResponderRes } | undefined>();
  const [chave, setChave] = useState(0); // força a questão a "zerar" ao voltar para ela

  const tema = TEMAS[gostos[0]] ?? 'Futebol';

  async function tentar(f: () => Promise<void>) {
    setCarregando(true);
    setErro(null);
    try {
      await f();
    } catch (e) {
      setErro(String(e));
    } finally {
      setCarregando(false);
    }
  }

  const entrar = (codigo: string) =>
    tentar(async () => {
      const a = await api.entrar({ codigo_turma: codigo, apelido, gostos });
      setAlunoId(a.aluno_id);
      // modo livre ainda não tem escolha de assunto na demo: cai em função do 2º grau
      const q = await api.questao({ aluno_id: a.aluno_id, habilidade_id: a.assunto ?? 'funcao_2grau' });
      setOriginal(q);
      setResultado(undefined);
      setEtapa('questao');
    });

  const responderOriginal = (alternativa: string, rascunho: string) =>
    tentar(async () => {
      const res = await api.responder({
        aluno_id: alunoId,
        questao_id: original!.questao_id,
        alternativa_id: alternativa,
        resolucao: rascunho || undefined,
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
      const q = (await buscarQuestao(id)) ?? original!;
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
  if (erro) return <Carregando texto={`Algo deu errado: ${erro}`} />;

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
              setEtapa('turma');
            }}
          />
        );
      case 'turma':
        return <TelaTurma onVoltar={() => setEtapa('interesses')} onEntrar={entrar} carregando={carregando} />;
      case 'questao':
        return (
          <TelaQuestao
            key={`q${chave}`}
            questao={original!}
            apelido={apelido}
            tema={tema}
            onFechar={() => setEtapa('turma')}
            onResponder={responderOriginal}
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
            onFechar={() => {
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
