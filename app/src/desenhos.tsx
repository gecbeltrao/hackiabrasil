// Desenhos "à mão" com rough.js (só o gerador, sem DOM) + react-native-svg.
import rough from 'roughjs';
import Svg, { Circle, Path, Text as SvgText } from 'react-native-svg';
import { cor } from './theme';

export const gerador = rough.generator();

export type Forma = ReturnType<typeof gerador.line>;

export function Rabisco({ formas }: { formas: Forma[] }) {
  return (
    <>
      {formas.flatMap((f, i) =>
        gerador.toPaths(f).map((p, j) => (
          <Path
            key={`${i}-${j}`}
            d={p.d}
            stroke={p.stroke === 'none' ? undefined : p.stroke}
            strokeWidth={p.strokeWidth}
            fill={p.fill ?? 'none'}
          />
        )),
      )}
    </>
  );
}

// Parábola da bola: sobe e volta ao chão em t₁ e t₂.
export function Parabola({ largura = 360 }: { largura?: number }) {
  const W = 360;
  const H = 150;
  const chao = 100;
  const t1 = 100;
  const t2 = 260;
  // y = chão − k·(x − t1)(t2 − x)
  const y = (x: number) => chao - 0.0045 * 1.4 * (x - t1) * (t2 - x);
  const pontos: [number, number][] = [];
  for (let x = 30; x <= 330; x += 10) pontos.push([x, y(x)]);
  const formas = [
    gerador.line(20, chao, 340, chao, { stroke: cor.texto2, strokeWidth: 1, roughness: 0.6, strokeLineDash: [4, 6] }),
    gerador.curve(pontos, { stroke: cor.tinta, strokeWidth: 2.5, roughness: 0.8, seed: 3 }),
  ];
  return (
    <Svg width={largura} height={(largura / W) * H} viewBox={`0 0 ${W} ${H}`}>
      <Rabisco formas={formas} />
      <Circle cx={(t1 + t2) / 2} cy={y((t1 + t2) / 2)} r={6} fill={cor.primaria} />
      <Circle cx={t1} cy={chao} r={6} fill={cor.tinta} />
      <Circle cx={t2} cy={chao} r={6} fill={cor.tinta} />
      <SvgText fontFamily="Inter_500Medium" x={t1} y={chao + 24} fontSize={14} fill={cor.tinta} textAnchor="middle">
        t₁
      </SvgText>
      <SvgText fontFamily="Inter_500Medium" x={t2} y={chao + 24} fontSize={14} fill={cor.tinta} textAnchor="middle">
        t₂
      </SvgText>
    </Svg>
  );
}

// Reta numérica: −n salta para +n ("o oposto do oposto").
export function RetaInversao({ n = 8, largura = 360 }: { n?: number; largura?: number }) {
  const W = 360;
  const H = 120;
  const y = 82;
  const formas = [
    gerador.line(30, y, 330, y, { stroke: cor.borda, strokeWidth: 3, roughness: 0.5 }),
    gerador.curve(
      [
        [70, y - 10],
        [180, y - 54],
        [288, y - 12],
      ],
      { stroke: cor.tinta, strokeWidth: 2, roughness: 1, strokeLineDash: [6, 6], seed: 7 },
    ),
    gerador.linearPath(
      [
        [278, y - 22],
        [290, y - 11],
        [292, y - 26],
      ],
      { stroke: cor.tinta, strokeWidth: 2, roughness: 0.6 },
    ),
  ];
  return (
    <Svg width={largura} height={(largura / W) * H} viewBox={`0 0 ${W} ${H}`}>
      <Rabisco formas={formas} />
      <SvgText fontFamily="Inter_500Medium" x={180} y={y - 58} fontSize={13} fill={cor.tinta} textAnchor="middle">
        inversão
      </SvgText>
      <Circle cx={70} cy={y} r={7} fill={cor.texto2} />
      <Circle cx={180} cy={y} r={4} fill={cor.texto2} />
      <Circle cx={290} cy={y} r={7} fill={cor.tinta} />
      <SvgText fontFamily="Inter_500Medium" x={70} y={y + 26} fontSize={14} fill={cor.texto2} textAnchor="middle">
        −{n}
      </SvgText>
      <SvgText fontFamily="Inter_500Medium" x={180} y={y + 26} fontSize={14} fill={cor.texto2} textAnchor="middle">
        0
      </SvgText>
      <SvgText fontFamily="Inter_500Medium" x={290} y={y + 26} fontSize={14} fill={cor.tinta} textAnchor="middle" fontWeight="bold">
        +{n}
      </SvgText>
    </Svg>
  );
}

// Quadro da explicação (lacuna sinal_menos_b): aparece em etapas, como alguém
// explicando no quadro: b = −5 → risca o "−b = −5" → seta "oposto" → +5 → conta certa.
// Sem coordenadas vindas da IA: só os números mudam.
export function QuadroSinal({ etapa, b = -5, largura = 360 }: { etapa: number; b?: number; largura?: number }) {
  const W = 360;
  const H = 250;
  const menosB = -b;
  const nb = (v: number) => (v < 0 ? `−${-v}` : `+${v}`);
  const s = (x: number) => (x < 0 ? `−${-x}` : `${x}`);
  const formas = [
    // 2: risco vermelho em cima do valor errado
    etapa >= 2 && gerador.line(184, 100, 238, 90, { stroke: cor.erro, strokeWidth: 2.5, roughness: 1, seed: 11 }),
    // 3: seta "oposto" do errado para o certo
    etapa >= 3 &&
      gerador.curve(
        [
          [222, 78],
          [262, 40],
          [300, 76],
        ],
        { stroke: cor.primaria, strokeWidth: 2.5, roughness: 0.9, seed: 13 },
      ),
    etapa >= 3 &&
      gerador.linearPath(
        [
          [288, 70],
          [301, 80],
          [306, 64],
        ],
        { stroke: cor.primaria, strokeWidth: 2.5, roughness: 0.6, seed: 14 },
      ),
    // 4: sublinhado de marca-texto na conta certa
    etapa >= 4 && gerador.line(40, 214, 320, 214, { stroke: cor.marcaTexto, strokeWidth: 10, roughness: 1.5, seed: 15 }),
  ].filter(Boolean) as Forma[];
  return (
    <Svg width={largura} height={(largura / W) * H} viewBox={`0 0 ${W} ${H}`}>
      <Rabisco formas={formas} />
      {etapa >= 1 ? (
        <SvgText fontFamily="Kalam_400Regular" x={180} y={34} fontSize={24} fill={cor.tinta} textAnchor="middle">
          b = {s(b)}
        </SvgText>
      ) : null}
      {etapa >= 1 ? (
        <>
          <SvgText fontFamily="Kalam_700Bold" x={176} y={106} fontSize={30} fill={cor.tinta} textAnchor="end">
            −b =
          </SvgText>
          <SvgText fontFamily="Kalam_700Bold" x={190} y={106} fontSize={30} fill={etapa >= 2 ? cor.erro : cor.tinta}>
            {s(b)}
          </SvgText>
        </>
      ) : null}
      {etapa >= 2 ? (
        <SvgText fontFamily="Inter_500Medium" x={212} y={136} fontSize={13} fill={cor.erro} textAnchor="middle">
          você escreveu
        </SvgText>
      ) : null}
      {etapa >= 3 ? (
        <>
          <SvgText fontFamily="Inter_500Medium" x={262} y={34} fontSize={13} fill={cor.primaria} textAnchor="middle">
            oposto
          </SvgText>
          <SvgText fontFamily="Kalam_700Bold" x={302} y={110} fontSize={34} fill={cor.primaria} textAnchor="middle">
            {nb(menosB)}
          </SvgText>
          <SvgText fontFamily="Kalam_400Regular" x={180} y={166} fontSize={20} fill={cor.texto2} textAnchor="middle">
            −({s(b)}) = {nb(menosB)}
          </SvgText>
        </>
      ) : null}
      {etapa >= 4 ? (
        <SvgText fontFamily="Kalam_700Bold" x={180} y={208} fontSize={24} fill={cor.tinta} textAnchor="middle">
          t = ({menosB} ± 1) / 2 → 3 ou 2
        </SvgText>
      ) : null}
    </Svg>
  );
}
