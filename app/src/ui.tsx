import { MaterialIcons } from '@expo/vector-icons';
import { ReactNode } from 'react';
import {
  ActivityIndicator,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  TextInputProps,
  View,
  ViewStyle,
} from 'react-native';
import { cor, fonte, raio } from './theme';

export type Icone = keyof typeof MaterialIcons.glyphMap;

// Tela com rolagem, largura de celular centralizada (fica bem no telão).
export function Tela({ children, rodape }: { children: ReactNode; rodape?: ReactNode }) {
  return (
    <View style={s.raiz}>
      <ScrollView contentContainerStyle={s.rolagem}>
        <View style={s.coluna}>{children}</View>
      </ScrollView>
      {rodape ? (
        <View style={s.rodapeFundo}>
          <View style={[s.coluna, s.rodape]}>{rodape}</View>
        </View>
      ) : null}
    </View>
  );
}

export function Topo({
  esquerda,
  onEsquerda,
  centro,
  direita,
}: {
  esquerda?: 'close' | 'arrow-back';
  onEsquerda?: () => void;
  centro?: ReactNode;
  direita?: ReactNode;
}) {
  return (
    <View style={s.topo}>
      <View style={s.topoLado}>
        {esquerda ? (
          <Pressable onPress={onEsquerda} style={s.topoBotao} hitSlop={8}>
            <MaterialIcons name={esquerda} size={24} color={cor.tinta} />
          </Pressable>
        ) : null}
      </View>
      <View style={s.topoCentro}>
        {typeof centro === 'string' ? <Text style={s.topoTexto}>{centro}</Text> : centro}
      </View>
      <View style={[s.topoLado, { alignItems: 'flex-end' }]}>{direita}</View>
    </View>
  );
}

export function Progresso({ valor, passos }: { valor: number; passos?: number }) {
  if (passos) {
    return (
      <View style={s.passos}>
        {Array.from({ length: passos }).map((_, i) => (
          <View key={i} style={[s.passo, i < valor && { backgroundColor: cor.primaria }]} />
        ))}
      </View>
    );
  }
  return (
    <View style={s.barra}>
      <View style={[s.barraCheia, { width: `${Math.round(valor * 100)}%` }]} />
    </View>
  );
}

export const Sobretitulo = ({ children }: { children: ReactNode }) => (
  <Text style={s.sobretitulo}>{children}</Text>
);
export const Titulo = ({ children, centro }: { children: ReactNode; centro?: boolean }) => (
  <Text style={[s.titulo, centro && { textAlign: 'center' }]}>{children}</Text>
);
export const Subtitulo = ({ children, centro }: { children: ReactNode; centro?: boolean }) => (
  <Text style={[s.subtitulo, centro && { textAlign: 'center' }]}>{children}</Text>
);
export const Rotulo = ({ children }: { children: ReactNode }) => <Text style={s.rotulo}>{children}</Text>;
export const Corpo = ({ children, style }: { children: ReactNode; style?: object }) => (
  <Text style={[s.corpo, style]}>{children}</Text>
);
export const Mono = ({ children, grande }: { children: ReactNode; grande?: boolean }) => (
  <Text style={[s.mono, grande && { fontSize: 22 }]}>{children}</Text>
);

export function Cartao({
  children,
  tom = 'destaque',
  style,
}: {
  children: ReactNode;
  tom?: 'destaque' | 'suave' | 'cinza' | 'branco';
  style?: ViewStyle;
}) {
  const fundo = { destaque: cor.destaque, suave: cor.suave, cinza: cor.cinza, branco: cor.branco }[tom];
  return <View style={[s.cartao, { backgroundColor: fundo }, style]}>{children}</View>;
}

export function Bolha({ icone, tamanho = 52 }: { icone: Icone; tamanho?: number }) {
  return (
    <View style={[s.bolha, { width: tamanho, height: tamanho }]}>
      <MaterialIcons name={icone} size={tamanho * 0.5} color={cor.tinta} />
    </View>
  );
}

export function Caixinha({ children }: { children: ReactNode }) {
  return <View style={s.caixinha}>{children}</View>;
}

export function Etiqueta({ children, tom = 'branco' }: { children: ReactNode; tom?: 'branco' | 'erro' | 'cinza' }) {
  const estilo =
    tom === 'erro'
      ? { backgroundColor: cor.erroFundo, color: cor.erro }
      : tom === 'cinza'
        ? { backgroundColor: cor.cinza, color: cor.texto2 }
        : { backgroundColor: cor.branco, color: cor.primaria };
  return (
    <Text style={[s.etiqueta, { backgroundColor: estilo.backgroundColor, color: estilo.color }]}>{children}</Text>
  );
}

export function BotaoPrimario({
  children,
  onPress,
  desabilitado,
  carregando,
  seta,
}: {
  children: ReactNode;
  onPress: () => void;
  desabilitado?: boolean;
  carregando?: boolean;
  seta?: boolean;
}) {
  const off = desabilitado || carregando;
  return (
    <Pressable onPress={onPress} disabled={off} style={[s.botao, off && { opacity: 0.45 }]}>
      {carregando ? (
        <ActivityIndicator color={cor.branco} />
      ) : (
        <>
          <Text style={s.botaoTexto}>{children}</Text>
          {seta ? <MaterialIcons name="arrow-forward" size={22} color={cor.branco} /> : null}
        </>
      )}
    </Pressable>
  );
}

export function BotaoTexto({ children, onPress, azul }: { children: ReactNode; onPress: () => void; azul?: boolean }) {
  return (
    <Pressable onPress={onPress} style={s.botaoTextoCaixa}>
      <Text style={[s.botaoTextoTexto, azul && { color: cor.primaria }]}>{children}</Text>
    </Pressable>
  );
}

export function Alternativa({
  letra,
  texto,
  selecionada,
  estado,
  onPress,
}: {
  letra: string;
  texto: string;
  selecionada: boolean;
  estado?: 'certa' | 'errada';
  onPress: () => void;
}) {
  const escura = selecionada && estado !== 'errada';
  return (
    <Pressable
      onPress={onPress}
      style={[
        s.alt,
        escura && { backgroundColor: cor.tinta },
        estado === 'errada' && { backgroundColor: cor.erroFundo },
      ]}
    >
      <View style={[s.altLetra, escura && { backgroundColor: cor.primaria }]}>
        <Text style={[s.altLetraTexto, escura && { color: cor.branco }]}>{letra}</Text>
      </View>
      <Text style={[s.altTexto, escura && { color: cor.branco }, estado === 'errada' && { color: cor.erro }]}>
        {texto}
      </Text>
      {selecionada ? (
        <View style={[s.altCheck, estado === 'errada' && { backgroundColor: cor.erro }]}>
          <MaterialIcons name={estado === 'errada' ? 'close' : 'check'} size={18} color={escura ? cor.tinta : cor.branco} />
        </View>
      ) : null}
    </Pressable>
  );
}

export function Chip({
  icone,
  texto,
  ativo,
  onPress,
}: {
  icone: Icone;
  texto: string;
  ativo: boolean;
  onPress: () => void;
}) {
  return (
    <Pressable onPress={onPress} style={[s.chip, ativo && { backgroundColor: cor.tinta }]}>
      <MaterialIcons name={icone} size={20} color={ativo ? cor.branco : cor.texto2} />
      <Text style={[s.chipTexto, ativo && { color: cor.branco }]}>{texto}</Text>
      {ativo ? <MaterialIcons name="check" size={18} color={cor.branco} /> : null}
    </Pressable>
  );
}

export function Campo({ rotulo, icone, ...props }: TextInputProps & { rotulo: string; icone?: Icone }) {
  return (
    <View style={{ gap: 8 }}>
      {rotulo ? <Text style={s.campoRotulo}>{rotulo}</Text> : null}
      <View style={s.campo}>
        <TextInput placeholderTextColor={cor.texto2} style={s.campoInput} {...props} />
        {icone ? <MaterialIcons name={icone} size={22} color={cor.texto2} /> : null}
      </View>
    </View>
  );
}

export function Carregando({ texto }: { texto: string }) {
  return (
    <View style={[s.raiz, { alignItems: 'center', justifyContent: 'center', gap: 16 }]}>
      <ActivityIndicator size="large" color={cor.primaria} />
      <Text style={s.subtitulo}>{texto}</Text>
    </View>
  );
}

const s = StyleSheet.create({
  raiz: { flex: 1, backgroundColor: cor.fundo },
  rolagem: { paddingHorizontal: 20, paddingTop: 16, paddingBottom: 32 },
  coluna: { width: '100%', maxWidth: 480, alignSelf: 'center', gap: 20 },
  rodapeFundo: { backgroundColor: cor.fundo, paddingHorizontal: 20, paddingTop: 8, paddingBottom: 20 },
  rodape: { gap: 4 },

  topo: { flexDirection: 'row', alignItems: 'center', minHeight: 48 },
  topoLado: { width: 56 },
  topoBotao: {
    width: 44,
    height: 44,
    borderRadius: 22,
    backgroundColor: cor.cinza,
    alignItems: 'center',
    justifyContent: 'center',
  },
  topoCentro: { flex: 1, alignItems: 'center' },
  topoTexto: { fontFamily: fonte.textoMedio, fontSize: 15, color: cor.texto2 },

  barra: { height: 6, borderRadius: 3, backgroundColor: cor.borda, overflow: 'hidden' },
  barraCheia: { height: 6, backgroundColor: cor.primaria },
  passos: { flexDirection: 'row', gap: 6 },
  passo: { flex: 1, height: 6, borderRadius: 3, backgroundColor: cor.borda },

  sobretitulo: { fontFamily: fonte.textoMedio, fontSize: 13, letterSpacing: 1, color: cor.texto2, textTransform: 'uppercase' },
  titulo: { fontFamily: fonte.titulo, fontSize: 30, lineHeight: 38, letterSpacing: -0.6, color: cor.texto },
  subtitulo: { fontFamily: fonte.texto, fontSize: 16, lineHeight: 24, color: cor.texto2 },
  rotulo: { fontFamily: fonte.textoMedio, fontSize: 12, letterSpacing: 1, color: cor.texto2, textTransform: 'uppercase' },
  corpo: { fontFamily: fonte.texto, fontSize: 16, lineHeight: 25, color: cor.texto },
  mono: { fontFamily: fonte.mono, fontSize: 17, color: cor.texto },

  cartao: { borderRadius: raio.card, padding: 22, gap: 14 },
  bolha: { borderRadius: 999, backgroundColor: cor.branco, alignItems: 'center', justifyContent: 'center' },
  caixinha: {
    backgroundColor: cor.branco,
    borderRadius: 18,
    paddingHorizontal: 18,
    paddingVertical: 14,
    flexDirection: 'row',
    alignItems: 'center',
    flexWrap: 'wrap',
    gap: 10,
  },
  etiqueta: {
    fontFamily: fonte.textoMedio,
    fontSize: 13,
    paddingHorizontal: 12,
    paddingVertical: 5,
    borderRadius: 999,
    overflow: 'hidden',
    alignSelf: 'flex-start',
  },

  botao: {
    backgroundColor: cor.tinta,
    borderRadius: raio.botao,
    minHeight: 60,
    paddingHorizontal: 24,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 10,
  },
  botaoTexto: { fontFamily: fonte.tituloMedio, fontSize: 18, color: cor.branco },
  botaoTextoCaixa: { paddingVertical: 14, alignItems: 'center' },
  botaoTextoTexto: { fontFamily: fonte.textoMedio, fontSize: 16, color: cor.texto2 },

  alt: {
    backgroundColor: cor.cinza,
    borderRadius: 24,
    minHeight: 68,
    paddingHorizontal: 18,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 16,
  },
  altLetra: {
    width: 38,
    height: 38,
    borderRadius: 19,
    backgroundColor: cor.branco,
    alignItems: 'center',
    justifyContent: 'center',
  },
  altLetraTexto: { fontFamily: fonte.textoForte, fontSize: 15, color: cor.texto },
  altTexto: { flex: 1, fontFamily: fonte.textoMedio, fontSize: 18, letterSpacing: 0.5, color: cor.texto },
  altCheck: {
    width: 30,
    height: 30,
    borderRadius: 15,
    backgroundColor: cor.branco,
    alignItems: 'center',
    justifyContent: 'center',
  },

  chip: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    backgroundColor: cor.cinza,
    borderRadius: raio.chip,
    paddingHorizontal: 18,
    paddingVertical: 12,
  },
  chipTexto: { fontFamily: fonte.textoMedio, fontSize: 16, color: cor.texto2 },

  campoRotulo: { fontFamily: fonte.textoMedio, fontSize: 15, color: cor.texto2, marginLeft: 4 },
  campo: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: cor.cinza,
    borderRadius: raio.campo,
    paddingHorizontal: 20,
    minHeight: 60,
  },
  campoInput: { flex: 1, fontFamily: fonte.texto, fontSize: 17, color: cor.texto, paddingVertical: 14 },
});
