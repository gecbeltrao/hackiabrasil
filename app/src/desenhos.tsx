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
