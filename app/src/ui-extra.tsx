// Peças extras na identidade "caderno", montadas com as de ui.tsx.
// Ficam num arquivo separado para não conflitar com mudanças do time em ui.tsx.
import { MaterialIcons } from '@expo/vector-icons';
import { router, type Href } from 'expo-router';
import { ReactNode } from 'react';
import { Pressable, Text, View } from 'react-native';
import Svg from 'react-native-svg';

import type { Status } from './api';
import { gerador, Rabisco } from './desenhos';
import { cor, fonte } from './theme';
import { Bolha, BotaoPrimario, Carregando, Corpo, Icone, Rabiscado, Tela, Titulo } from './ui';

// ---------- Etiqueta de status (dominado / aprendendo / lacuna) ----------

const STATUS: Record<Status, { texto: string; cor: string; fundo: string }> = {
  domina: { texto: 'Dominado', cor: cor.certo, fundo: '#e3f4e8' },
  aprendendo: { texto: 'Aprendendo', cor: cor.primaria, fundo: cor.destaque },
  travado: { texto: 'Lacuna', cor: cor.erro, fundo: cor.erroFundo },
};

export function EtiquetaStatus({ status, texto }: { status: Status; texto?: string }) {
  const s = STATUS[status];
  return (
    <View style={{ alignSelf: 'flex-start', paddingHorizontal: 10, paddingVertical: 3, backgroundColor: s.fundo, transform: [{ rotate: '-1.5deg' }] }}>
      <Text style={{ fontFamily: fonte.mao, fontSize: 15, color: s.cor }}>{texto ?? s.texto}</Text>
    </View>
  );
}

// ---------- Linha de lista (folha branca com contorno à mão) ----------

export function Linha({
  titulo,
  detalhe,
  icone,
  direita,
  onPress,
  semente = 21,
}: {
  titulo: string;
  detalhe?: string;
  icone?: Icone;
  direita?: ReactNode;
  onPress?: () => void;
  semente?: number;
}) {
  const conteudo = (
    <Rabiscado
      style={{ flexDirection: 'row', alignItems: 'center', gap: 14, paddingHorizontal: 16, paddingVertical: 12, minHeight: 64 }}
      traco={{ fundo: cor.branco, contorno: cor.borda, espessura: 1.3, semente }}
    >
      {icone ? <Bolha icone={icone} tamanho={40} /> : null}
      <View style={{ flex: 1, gap: 2 }}>
        <Text style={{ fontFamily: fonte.textoMedio, fontSize: 16, color: cor.texto }}>{titulo}</Text>
        {detalhe ? <Text style={{ fontFamily: fonte.texto, fontSize: 14, color: cor.texto2 }}>{detalhe}</Text> : null}
      </View>
      {direita ?? (onPress ? <MaterialIcons name="chevron-right" size={24} color={cor.texto2} /> : null)}
    </Rabiscado>
  );
  return onPress ? (
    <Pressable onPress={onPress} accessibilityRole="button">
      {conteudo}
    </Pressable>
  ) : (
    conteudo
  );
}

// ---------- Número grande (indicadores do painel) ----------

export function Numero({ valor, rotulo }: { valor: string | number; rotulo: string }) {
  return (
    <View style={{ gap: 2 }}>
      <Text style={{ fontFamily: fonte.titulo, fontSize: 40, lineHeight: 46, color: cor.tinta }}>{valor}</Text>
      <Text style={{ fontFamily: fonte.texto, fontSize: 14, color: cor.texto2 }}>{rotulo}</Text>
    </View>
  );
}

// ---------- Texto de apoio ----------

export function TituloCartao({ children }: { children: ReactNode }) {
  return <Text style={{ fontFamily: fonte.tituloMedio, fontSize: 20, color: cor.texto }}>{children}</Text>;
}

export function Citacao({ texto, autor }: { texto: string; autor: string }) {
  return (
    <View style={{ alignItems: 'center', gap: 4, marginTop: 8 }}>
      <Text style={{ fontFamily: fonte.texto, fontSize: 15, color: cor.texto2, textAlign: 'center' }}>“{texto}”</Text>
      <Text style={{ fontFamily: fonte.texto, fontSize: 14, color: cor.texto2 }}>— {autor}</Text>
    </View>
  );
}

/** Lista com marcador à caneta. */
export function Itens({ itens }: { itens: readonly string[] }) {
  return (
    <View style={{ gap: 10 }}>
      {itens.map((t, i) => (
        <View key={i} style={{ flexDirection: 'row', gap: 10 }}>
          <Text style={{ fontFamily: fonte.titulo, fontSize: 18, color: cor.primaria }}>•</Text>
          <Text style={{ flex: 1, fontFamily: fonte.texto, fontSize: 16, lineHeight: 24, color: cor.texto }}>{t}</Text>
        </View>
      ))}
    </View>
  );
}

// ---------- Abas inferiores (vão no rodapé da Tela) ----------

export type Aba = { rota: Href; icone: Icone; rotulo: string };

export const ABAS_ALUNO: Aba[] = [
  { rota: '/aluno/inicio', icone: 'home', rotulo: 'Início' },
  { rota: '/aluno/trilha', icone: 'route', rotulo: 'Trilha' },
  { rota: '/aluno/atividades', icone: 'assignment', rotulo: 'Atividades' },
  { rota: '/aluno/progresso', icone: 'insights', rotulo: 'Progresso' },
];

export const ABAS_PROFESSORA: Aba[] = [
  { rota: '/professor', icone: 'groups', rotulo: 'Turmas' },
  { rota: '/professor/diagnostico', icone: 'insights', rotulo: 'Diagnóstico' },
  { rota: '/professor/atividade', icone: 'assignment', rotulo: 'Atividades' },
  { rota: '/professor/alunos', icone: 'badge', rotulo: 'Alunos' },
];

export function Abas({ abas, ativa }: { abas: Aba[]; ativa: string }) {
  return (
    <View style={{ flexDirection: 'row', justifyContent: 'space-around' }} accessibilityRole="tablist">
      {abas.map(a => {
        const on = a.rotulo === ativa;
        return (
          <Pressable
            key={a.rotulo}
            onPress={() => !on && router.replace(a.rota)}
            accessibilityRole="tab"
            accessibilityState={{ selected: on }}
            style={{ alignItems: 'center', minWidth: 64, minHeight: 48, justifyContent: 'center' }}
          >
            <MaterialIcons name={a.icone} size={24} color={on ? cor.primaria : cor.texto2} />
            <Text style={{ fontFamily: on ? fonte.titulo : fonte.mao, fontSize: 15, color: on ? cor.primaria : cor.texto2 }}>
              {a.rotulo}
            </Text>
            {on ? (
              <Svg width={44} height={6}>
                <Rabisco formas={[gerador.line(2, 3, 42, 3, { stroke: cor.marcaTexto, strokeWidth: 5, roughness: 1, seed: 4 })]} />
              </Svg>
            ) : (
              <View style={{ height: 6 }} />
            )}
          </Pressable>
        );
      })}
    </View>
  );
}

/** Botão redondo de ícone (mesmo traço do botão voltar do Topo). */
export function BotaoIcone({ icone, rotulo, onPress, aviso }: { icone: Icone; rotulo: string; onPress: () => void; aviso?: boolean }) {
  return (
    <Pressable onPress={onPress} hitSlop={8} accessibilityRole="button" accessibilityLabel={rotulo}>
      <Rabiscado style={{ width: 46, height: 46, alignItems: 'center', justifyContent: 'center' }} traco={{ forma: 'circulo', fundo: cor.branco, semente: 4 }}>
        <MaterialIcons name={icone} size={22} color={cor.tinta} />
        {aviso ? <View style={{ position: 'absolute', top: 9, right: 10, width: 9, height: 9, borderRadius: 5, backgroundColor: cor.erro }} /> : null}
      </Rabiscado>
    </Pressable>
  );
}

/** Opção selecionável grande (escolha de perfil / modo). */
export function Opcao({
  icone,
  titulo,
  texto,
  ativa,
  onPress,
  semente = 30,
}: {
  icone: Icone;
  titulo: string;
  texto: string;
  ativa: boolean;
  onPress: () => void;
  semente?: number;
}) {
  return (
    <Pressable onPress={onPress} accessibilityRole="radio" accessibilityState={{ checked: ativa }}>
      <Rabiscado
        style={{ padding: 22, gap: 12 }}
        traco={{
          fundo: ativa ? cor.destaque : cor.branco,
          marca: ativa ? cor.marcaTexto : undefined,
          contorno: ativa ? cor.tinta : cor.borda,
          espessura: ativa ? 2.4 : 1.4,
          semente,
        }}
      >
        <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
          <Bolha icone={icone} tamanho={48} />
          {ativa ? <MaterialIcons name="check" size={30} color={cor.primaria} /> : null}
        </View>
        <TituloCartao>{titulo}</TituloCartao>
        <Text style={{ fontFamily: fonte.texto, fontSize: 15, lineHeight: 23, color: ativa ? cor.texto : cor.texto2 }}>{texto}</Text>
      </Rabiscado>
    </Pressable>
  );
}

// ---------- Estado de carregamento / erro de uma tela que lê a API ----------

/** Devolve a tela de espera ou de erro; null quando os dados chegaram. */
export function EsperaApi({ carregando, erro, onTentar }: { carregando: boolean; erro: string | null; onTentar: () => void }) {
  if (erro)
    return (
      <Tela rodape={<BotaoPrimario onPress={onTentar}>Tentar de novo</BotaoPrimario>}>
        <Titulo>Ops, algo deu errado</Titulo>
        <Corpo>{erro}</Corpo>
      </Tela>
    );
  if (carregando) return <Carregando texto="Carregando…" />;
  return null;
}
