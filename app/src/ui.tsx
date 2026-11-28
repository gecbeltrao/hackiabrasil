import { MaterialIcons } from "@expo/vector-icons";
import { ReactNode, useState } from "react";
import {
  ActivityIndicator,
  LayoutChangeEvent,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  TextInputProps,
  View,
  ViewStyle,
} from "react-native";
import Svg, { Defs, Path, Pattern, Rect } from "react-native-svg";
import { gerador, Rabisco } from "./desenhos";
import { cor, fonte } from "./theme";

export type Icone = keyof typeof MaterialIcons.glyphMap;

// ---------- Base: caixa com contorno desenhado à mão ----------

type Traco = {
  fundo?: string; // preenchimento sólido
  marca?: string; // hachura de marca-texto por cima
  contorno?: string;
  espessura?: number;
  forma?: "caixa" | "circulo";
  semente?: number;
};

// View cujo fundo é um retângulo (ou círculo) rough.js do tamanho dela.
// A semente fixa evita que o traço "trema" a cada render.
export function Rabiscado({
  children,
  style,
  traco,
}: {
  children?: ReactNode;
  style?: ViewStyle | ViewStyle[];
  traco: Traco;
}) {
  const [t, setT] = useState({ x: 0, y: 0, w: 0, h: 0 });
  const onLayout = (e: LayoutChangeEvent) => {
    const { x, y, width, height } = e.nativeEvent.layout;
    if (
      Math.abs(width - t.w) > 1 ||
      Math.abs(height - t.h) > 1 ||
      x !== t.x ||
      y !== t.y
    )
      setT({ x, y, w: width, h: height });
  };
  const {
    fundo,
    marca,
    contorno = cor.tinta,
    espessura = 1.6,
    forma = "caixa",
    semente = 1,
  } = traco;
  const formas = [];
  if (t.w > 0) {
    const m = 3;
    if (forma === "circulo") {
      const d = Math.min(t.w, t.h) - m * 2;
      if (fundo)
        formas.push(
          gerador.circle(t.w / 2, t.h / 2, d, {
            fill: fundo,
            fillStyle: "solid",
            stroke: "none",
            seed: semente,
          }),
        );
      if (marca)
        formas.push(
          gerador.circle(t.w / 2, t.h / 2, d, {
            fill: marca,
            fillStyle: "hachure",
            hachureGap: 4,
            fillWeight: 2.5,
            stroke: "none",
            seed: semente,
          }),
        );
      formas.push(
        gerador.circle(t.w / 2, t.h / 2, d, {
          stroke: contorno,
          strokeWidth: espessura,
          roughness: 1.1,
          seed: semente,
        }),
      );
    } else {
      const r = [m, m, t.w - m * 2, t.h - m * 2] as const;
      if (fundo)
        formas.push(
          gerador.rectangle(...r, {
            fill: fundo,
            fillStyle: "solid",
            stroke: "none",
            seed: semente,
          }),
        );
      if (marca)
        formas.push(
          gerador.rectangle(...r, {
            fill: marca,
            fillStyle: "hachure",
            hachureAngle: -30,
            hachureGap: 8,
            fillWeight: 2.5,
            stroke: "none",
            roughness: 1.4,
            seed: semente,
          }),
        );
      formas.push(
        gerador.rectangle(...r, {
          stroke: contorno,
          strokeWidth: espessura,
          roughness: 1.3,
          bowing: 1.2,
          seed: semente,
        }),
      );
    }
  }
  // O conteúdo fica numa View posicionada com zIndex, senão (na web) o SVG
  // absoluto do fundo pinta por cima de filhos que também são SVG.
  const plano = StyleSheet.flatten(style) ?? {};
  return (
    <View style={{ alignSelf: plano.alignSelf, flex: plano.flex }}>
      {t.w > 0 ? (
        <Svg
          style={{ position: "absolute", left: t.x, top: t.y }}
          width={t.w}
          height={t.h}
          pointerEvents="none"
        >
          <Rabisco formas={formas} />
        </Svg>
      ) : null}
      <View
        style={[style, { position: "relative", zIndex: 1 }]}
        onLayout={onLayout}
      >
        {children}
      </View>
    </View>
  );
}

// Papel quadriculado de fundo.
function Quadriculado() {
  return (
    <Svg
      style={StyleSheet.absoluteFill}
      width="100%"
      height="100%"
      pointerEvents="none"
    >
      <Defs>
        <Pattern
          id="grade"
          width={24}
          height={24}
          patternUnits="userSpaceOnUse"
        >
          <Path
            d="M 24 0 L 0 0 0 24"
            fill="none"
            stroke={cor.grade}
            strokeWidth={1}
          />
        </Pattern>
      </Defs>
      <Rect width="100%" height="100%" fill="url(#grade)" />
    </Svg>
  );
}

// ---------- Estrutura de tela ----------

export function Tela({
  children,
  rodape,
}: {
  children: ReactNode;
  rodape?: ReactNode;
}) {
  return (
    <View style={s.raiz}>
      <Quadriculado />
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
  esquerda?: "close" | "arrow-back";
  onEsquerda?: () => void;
  centro?: ReactNode;
  direita?: ReactNode;
}) {
  return (
    <View style={s.topo}>
      <View style={s.topoLado}>
        {esquerda ? (
          <Pressable
            onPress={onEsquerda}
            hitSlop={8}
            accessibilityLabel={esquerda === "close" ? "Fechar" : "Voltar"}
          >
            <Rabiscado
              style={s.topoBotao}
              traco={{ forma: "circulo", fundo: cor.branco, semente: 4 }}
            >
              <MaterialIcons name={esquerda} size={22} color={cor.tinta} />
            </Rabiscado>
          </Pressable>
        ) : null}
      </View>
      <View style={s.topoCentro}>
        {typeof centro === "string" ? (
          <Text style={s.topoTexto}>{centro}</Text>
        ) : (
          centro
        )}
      </View>
      <View style={[s.topoLado, { alignItems: "flex-end" }]}>{direita}</View>
    </View>
  );
}

// Progresso como traço de caneta sobre uma linha a lápis.
export function Progresso({
  valor,
  passos,
}: {
  valor: number;
  passos?: number;
}) {
  const [w, setW] = useState(0);
  const frac = passos ? valor / passos : valor;
  const formas =
    w > 0
      ? [
          gerador.line(2, 6, w - 2, 6, {
            stroke: cor.borda,
            strokeWidth: 2,
            roughness: 0.8,
            seed: 2,
          }),
          ...(frac > 0
            ? [
                gerador.line(2, 6, Math.max(8, (w - 2) * frac), 6, {
                  stroke: cor.primaria,
                  strokeWidth: 4,
                  roughness: 1,
                  seed: 3,
                }),
              ]
            : []),
        ]
      : [];
  return (
    <View
      style={{ height: 12 }}
      onLayout={(e) => setW(e.nativeEvent.layout.width)}
    >
      {w > 0 ? (
        <Svg width={w} height={12}>
          <Rabisco formas={formas} />
        </Svg>
      ) : null}
    </View>
  );
}

// ---------- Texto ----------

export const Sobretitulo = ({ children }: { children: ReactNode }) => (
  <Text style={s.sobretitulo}>{children}</Text>
);

// Título em letra de mão com sublinhado rabiscado.
export function Titulo({
  children,
  centro,
}: {
  children: ReactNode;
  centro?: boolean;
}) {
  return (
    <View style={{ alignItems: centro ? "center" : "flex-start", gap: 2 }}>
      <Text style={[s.titulo, centro && { textAlign: "center" }]}>
        {children}
      </Text>
      <Svg width={130} height={12}>
        <Rabisco
          formas={[
            gerador.curve(
              [
                [4, 8],
                [40, 4],
                [80, 7],
                [126, 3],
              ],
              {
                stroke: cor.marcaTexto,
                strokeWidth: 5,
                roughness: 1.2,
                seed: 9,
              },
            ),
          ]}
        />
      </Svg>
    </View>
  );
}

export const Subtitulo = ({
  children,
  centro,
}: {
  children: ReactNode;
  centro?: boolean;
}) => (
  <Text style={[s.subtitulo, centro && { textAlign: "center" }]}>
    {children}
  </Text>
);
export const Rotulo = ({ children }: { children: ReactNode }) => (
  <Text style={s.rotulo}>{children}</Text>
);
export const Corpo = ({
  children,
  style,
}: {
  children: ReactNode;
  style?: object;
}) => <Text style={[s.corpo, style]}>{children}</Text>;
export const Mono = ({
  children,
  grande,
}: {
  children: ReactNode;
  grande?: boolean;
}) => <Text style={[s.mono, grande && { fontSize: 26 }]}>{children}</Text>;

// ---------- Blocos ----------

const TONS = {
  destaque: { fundo: cor.destaque, marca: cor.marcaTexto }, // marca-texto
  suave: { fundo: cor.branco }, // folha branca
  cinza: { fundo: cor.cinza }, // papel envelhecido
  branco: { fundo: cor.branco },
};

export function Cartao({
  children,
  tom = "destaque",
  style,
}: {
  children: ReactNode;
  tom?: "destaque" | "suave" | "cinza" | "branco";
  style?: ViewStyle;
}) {
  const t = TONS[tom];
  return (
    <Rabiscado
      style={[s.cartao, style ?? {}]}
      traco={{
        fundo: t.fundo,
        marca: "marca" in t ? t.marca : undefined,
        semente: 11,
      }}
    >
      {children}
    </Rabiscado>
  );
}

export function Bolha({
  icone,
  tamanho = 52,
}: {
  icone: Icone;
  tamanho?: number;
}) {
  return (
    <View
      accessibilityElementsHidden
      importantForAccessibility="no-hide-descendants"
    >
      <Rabiscado
        style={{
          width: tamanho,
          height: tamanho,
          alignItems: "center",
          justifyContent: "center",
        }}
        traco={{ forma: "circulo", fundo: cor.branco, semente: 5 }}
      >
        <MaterialIcons
          name={icone}
          size={tamanho * 0.48}
          color={cor.primaria}
        />
      </Rabiscado>
    </View>
  );
}

export function Caixinha({ children }: { children: ReactNode }) {
  return (
    <Rabiscado
      style={s.caixinha}
      traco={{
        fundo: cor.branco,
        contorno: cor.borda,
        espessura: 1.2,
        semente: 6,
      }}
    >
      {children}
    </Rabiscado>
  );
}

export function Etiqueta({
  children,
  tom = "branco",
}: {
  children: ReactNode;
  tom?: "branco" | "erro" | "cinza";
}) {
  const c =
    tom === "erro" ? cor.erro : tom === "cinza" ? cor.texto2 : cor.primaria;
  const fundo = tom === "erro" ? cor.erroFundo : cor.destaque;
  return (
    <View style={[s.etiqueta, { backgroundColor: fundo }]}>
      <Text style={[s.etiquetaTexto, { color: c }]}>{children}</Text>
    </View>
  );
}

// ---------- Botões ----------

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
    <Pressable
      onPress={onPress}
      disabled={off}
      accessibilityRole="button"
      accessibilityState={{ disabled: !!off, busy: !!carregando }}
    >
      <Rabiscado
        style={s.botao}
        traco={
          desabilitado && !carregando
            ? {
                fundo: cor.cinza,
                contorno: cor.borda,
                espessura: 2,
                semente: 8,
              }
            : {
                fundo: cor.primaria,
                contorno: cor.tinta,
                espessura: 2,
                semente: 8,
              }
        }
      >
        {carregando ? (
          <ActivityIndicator color={cor.branco} />
        ) : (
          <>
            <Text style={[s.botaoTexto, desabilitado && { color: cor.texto2 }]}>
              {children}
            </Text>
            {seta ? (
              <MaterialIcons
                name="arrow-forward"
                size={22}
                color={desabilitado ? cor.texto2 : cor.branco}
              />
            ) : null}
          </>
        )}
      </Rabiscado>
    </Pressable>
  );
}

export function BotaoTexto({
  children,
  onPress,
  azul,
}: {
  children: ReactNode;
  onPress: () => void;
  azul?: boolean;
}) {
  return (
    <Pressable
      onPress={onPress}
      style={s.botaoTextoCaixa}
      accessibilityRole="button"
    >
      <Text
        style={[
          s.botaoTextoTexto,
          azul && { color: cor.primaria, textDecorationLine: "underline" },
        ]}
      >
        {children}
      </Text>
    </Pressable>
  );
}

// Alternativa: a letra é circulada à caneta quando escolhida;
// erro leva um X vermelho, acerto um visto verde.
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
  estado?: "certa" | "errada";
  onPress: () => void;
}) {
  const traco =
    estado === "errada"
      ? cor.erro
      : estado === "certa"
        ? cor.certo
        : selecionada
          ? cor.primaria
          : cor.tinta;
  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityState={{ selected: selecionada }}
    >
      <Rabiscado
        style={s.alt}
        traco={{
          fundo: estado === "errada" ? cor.erroFundo : cor.branco,
          marca: selecionada && !estado ? cor.destaque : undefined,
          contorno: traco,
          espessura: selecionada ? 2.6 : 1.4,
          semente: letra.charCodeAt(0),
        }}
      >
        <Rabiscado
          style={s.altLetra}
          traco={{
            forma: "circulo",
            fundo: selecionada ? traco : cor.branco,
            contorno: traco,
            espessura: selecionada ? 2.4 : 1.4,
            semente: letra.charCodeAt(0) + 3,
          }}
        >
          <Text style={[s.altLetraTexto, selecionada && { color: cor.branco }]}>
            {letra}
          </Text>
        </Rabiscado>
        <Text
          style={[
            s.altTexto,
            estado === "errada" && {
              color: cor.erro,
              textDecorationLine: "line-through",
            },
          ]}
        >
          {texto}
        </Text>
        {selecionada ? (
          <MaterialIcons
            name={estado === "errada" ? "close" : "check"}
            size={30}
            color={
              estado === "errada"
                ? cor.erro
                : estado === "certa"
                  ? cor.certo
                  : cor.primaria
            }
          />
        ) : null}
      </Rabiscado>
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
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityState={{ selected: ativo }}
    >
      <Rabiscado
        style={s.chip}
        traco={{
          fundo: ativo ? cor.destaque : cor.branco,
          marca: ativo ? cor.marcaTexto : undefined,
          contorno: ativo ? cor.tinta : cor.borda,
          espessura: ativo ? 2 : 1.3,
          semente: texto.length,
        }}
      >
        <MaterialIcons
          name={icone}
          size={20}
          color={ativo ? cor.tinta : cor.texto2}
        />
        <Text
          style={[
            s.chipTexto,
            ativo && { color: cor.tinta, fontFamily: fonte.textoForte },
          ]}
        >
          {texto}
        </Text>
        {ativo ? (
          <MaterialIcons name="check" size={18} color={cor.primaria} />
        ) : null}
      </Rabiscado>
    </Pressable>
  );
}

export function Campo({
  rotulo,
  icone,
  ...props
}: TextInputProps & { rotulo: string; icone?: Icone }) {
  // Na web o navegador desenha um contorno retangular ao focar o campo;
  // escondemos esse e mostramos o foco no próprio traço (caneta azul, mais grosso).
  const [foco, setFoco] = useState(false);
  return (
    <View style={{ gap: 6 }}>
      {rotulo ? <Text style={s.campoRotulo}>{rotulo}</Text> : null}
      <Rabiscado
        style={s.campo}
        traco={{
          fundo: cor.branco,
          contorno: foco ? cor.primaria : cor.tinta,
          espessura: foco ? 2.6 : 1.4,
          semente: 12,
        }}
      >
        <TextInput
          placeholderTextColor={cor.texto2}
          style={s.campoInput}
          {...props}
          onFocus={(e) => {
            setFoco(true);
            props.onFocus?.(e);
          }}
          onBlur={(e) => {
            setFoco(false);
            props.onBlur?.(e);
          }}
        />
        {icone ? (
          <MaterialIcons name={icone} size={22} color={cor.texto2} />
        ) : null}
      </Rabiscado>
    </View>
  );
}

export function Carregando({ texto }: { texto: string }) {
  return (
    <View
      style={[
        s.raiz,
        { alignItems: "center", justifyContent: "center", gap: 16 },
      ]}
    >
      <ActivityIndicator size="large" color={cor.primaria} />
      <Text style={s.subtitulo}>{texto}</Text>
    </View>
  );
}

const s = StyleSheet.create({
  raiz: { flex: 1, backgroundColor: cor.fundo },
  rolagem: { paddingHorizontal: 20, paddingTop: 16, paddingBottom: 32 },
  coluna: { width: "100%", maxWidth: 480, alignSelf: "center", gap: 20 },
  rodapeFundo: {
    backgroundColor: cor.fundo,
    paddingHorizontal: 20,
    paddingTop: 10,
    paddingBottom: 20,
    borderTopWidth: 1,
    borderTopColor: cor.grade,
  },
  rodape: { gap: 2 },

  topo: { flexDirection: "row", alignItems: "center", minHeight: 48 },
  topoLado: { width: 56 },
  topoBotao: {
    width: 46,
    height: 46,
    alignItems: "center",
    justifyContent: "center",
  },
  topoCentro: { flex: 1, alignItems: "center" },
  topoTexto: { fontFamily: fonte.mao, fontSize: 18, color: cor.texto2 },

  sobretitulo: {
    fontFamily: fonte.textoForte,
    fontSize: 12,
    letterSpacing: 1.2,
    color: cor.primaria,
    textTransform: "uppercase",
  },
  titulo: {
    fontFamily: fonte.titulo,
    fontSize: 36,
    lineHeight: 42,
    color: cor.tinta,
  },
  subtitulo: {
    fontFamily: fonte.texto,
    fontSize: 16,
    lineHeight: 24,
    color: cor.texto2,
  },
  rotulo: {
    fontFamily: fonte.textoForte,
    fontSize: 12,
    letterSpacing: 1.2,
    color: cor.texto2,
    textTransform: "uppercase",
  },
  corpo: {
    fontFamily: fonte.texto,
    fontSize: 16,
    lineHeight: 25,
    color: cor.texto,
  },
  mono: { fontFamily: fonte.mono, fontSize: 21, color: cor.primaria },

  cartao: { padding: 22, gap: 14 },
  caixinha: {
    paddingHorizontal: 18,
    paddingVertical: 12,
    flexDirection: "row",
    alignItems: "center",
    flexWrap: "wrap",
    gap: 10,
  },
  etiqueta: {
    alignSelf: "flex-start",
    paddingHorizontal: 10,
    paddingVertical: 3,
    transform: [{ rotate: "-1.5deg" }],
  },
  etiquetaTexto: { fontFamily: fonte.mao, fontSize: 15 },

  botao: {
    minHeight: 60,
    paddingHorizontal: 24,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: 10,
  },
  botaoTexto: { fontFamily: fonte.titulo, fontSize: 22, color: cor.branco },
  botaoTextoCaixa: { paddingVertical: 12, alignItems: "center" },
  botaoTextoTexto: { fontFamily: fonte.mao, fontSize: 18, color: cor.texto2 },

  alt: {
    minHeight: 68,
    paddingHorizontal: 16,
    flexDirection: "row",
    alignItems: "center",
    gap: 14,
  },
  altLetra: {
    width: 40,
    height: 40,
    alignItems: "center",
    justifyContent: "center",
  },
  altLetraTexto: { fontFamily: fonte.titulo, fontSize: 19, color: cor.tinta },
  altTexto: { flex: 1, fontFamily: fonte.mao, fontSize: 21, color: cor.tinta },

  chip: {
    flexDirection: "row",
    alignItems: "center",
    gap: 8,
    paddingHorizontal: 16,
    paddingVertical: 11,
  },
  chipTexto: { fontFamily: fonte.textoMedio, fontSize: 16, color: cor.texto2 },

  campoRotulo: {
    fontFamily: fonte.mao,
    fontSize: 18,
    color: cor.texto2,
    marginLeft: 4,
  },
  campo: {
    flexDirection: "row",
    alignItems: "center",
    paddingHorizontal: 18,
    minHeight: 58,
  },
  campoInput: {
    flex: 1,
    fontFamily: fonte.mao,
    fontSize: 20,
    color: cor.primaria,
    paddingVertical: 12,
    outlineStyle: "none", // só tem efeito na web
  } as object,
});
