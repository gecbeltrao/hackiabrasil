// Desenhos "à mão" com rough.js (só o gerador, sem DOM) + react-native-svg.
import rough from 'roughjs';
import Svg, { Circle, Path, Text as SvgText } from 'react-native-svg';
import type { Lacuna } from './api';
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

// Quadro da explicação: aparece em etapas, como alguém explicando no quadro.
// 1) o que vale e o que o aluno escreveu · 2) risca o errado · 3) seta até o certo
// 4) a conta certa grifada. Um roteiro por lacuna; a IA não desenha nada.

interface Roteiro {
  topo: string; // linha de cima: o que se sabe
  rotulo: string; // começo da linha do meio
  rotuloX: number; // onde o rótulo termina
  errado: string; // o que o aluno escreveu
  erradoLarg: number; // largura aproximada do errado (para o risco)
  seta: string; // rótulo da seta
  regra: string; // regra em letra menor
  final: string; // a conta certa, grifada
  certo?: string; // valor certo à direita (sinal e Δ)
  fracao?: { cima: string; baixo: string }; // fração à direita (divisão)
  resumo: string; // o quadro em texto, para leitor de tela
}

// Roteiros da questão-exemplo t² − 5t + 6 = 0 (a = 1, b = −5, c = 6).
// Record garante, na compilação, um roteiro para cada lacuna nova.
export const ROTEIROS: Record<Lacuna, Roteiro> = {
  delta_sinal: {
    topo: 'Δ = b² − 4·a·c',
    rotulo: '−4ac =',
    rotuloX: 150,
    errado: '+24',
    erradoLarg: 50,
    seta: '− com + dá −',
    certo: '−24',
    regra: '−4·1·6 = −24',
    final: 'Δ = 25 − 24 = 1',
    resumo: 'Você escreveu −4ac = +24, mas menos vezes mais dá menos: −4·1·6 = −24. Conta certa: Δ = 25 − 24 = 1.',
  },
  sinal_menos_b: {
    topo: 'b = −5',
    rotulo: '−b =',
    rotuloX: 176,
    errado: '−5',
    erradoLarg: 46,
    seta: 'oposto',
    certo: '+5',
    regra: '−(−5) = +5',
    final: 't = (5 ± 1) / 2 → 3 ou 2',
    resumo: 'Você escreveu −b = −5, mas o oposto de −5 é +5. Conta certa: t = (5 ± 1) / 2, que dá 3 ou 2.',
  },
  divide_so_raiz: {
    topo: 't = (−b ± √Δ) / 2a',
    rotulo: 't =',
    rotuloX: 78,
    errado: '5 ± 1/2',
    erradoLarg: 104,
    seta: 'o 2 divide tudo',
    fracao: { cima: '5 ± 1', baixo: '2' },
    regra: '(5 + 1)/2   e   (5 − 1)/2',
    final: 't = (5 ± 1) / 2 → 3 ou 2',
    resumo: 'Você escreveu 5 ± 1/2, dividindo só a raiz. O 2 divide o numerador inteiro: t = (5 ± 1) / 2, que dá 3 ou 2.',
  },
};

export function QuadroErro({
  lacuna,
  etapa,
  largura = 360,
}: {
  lacuna: Lacuna;
  etapa: number;
  largura?: number;
}) {
  const W = 360;
  const H = 250;
  const r = ROTEIROS[lacuna];
  const x0 = r.rotuloX + 14; // início do errado
  const x1 = x0 + r.erradoLarg; // fim do errado
  const alvo = 292; // centro do certo / da fração
  const formas = [
    // 2: risco vermelho em cima do que o aluno escreveu
    etapa >= 2 && gerador.line(x0 - 4, 100, x1 + 4, 90, { stroke: cor.erro, strokeWidth: 2.5, roughness: 1, seed: 11 }),
    // 3: seta do errado até o certo
    etapa >= 3 &&
      gerador.curve(
        [
          [(x0 + x1) / 2, 74],
          [((x0 + x1) / 2 + alvo) / 2, 38],
          [alvo - 2, 62],
        ],
        { stroke: cor.primaria, strokeWidth: 2.5, roughness: 0.9, seed: 13 },
      ),
    etapa >= 3 &&
      gerador.linearPath(
        [
          [alvo - 14, 56],
          [alvo - 1, 66],
          [alvo + 4, 50],
        ],
        { stroke: cor.primaria, strokeWidth: 2.5, roughness: 0.6, seed: 14 },
      ),
    // 3 (divisão): traço de fração cobrindo o numerador inteiro
    etapa >= 3 && r.fracao && gerador.line(alvo - 44, 98, alvo + 44, 96, { stroke: cor.primaria, strokeWidth: 3, roughness: 0.8, seed: 16 }),
    // 4: marca-texto na conta certa
    etapa >= 4 && gerador.line(40, 214, 320, 214, { stroke: cor.marcaTexto, strokeWidth: 10, roughness: 1.5, seed: 15 }),
  ].filter(Boolean) as Forma[];
  return (
    <Svg width={largura} height={(largura / W) * H} viewBox={`0 0 ${W} ${H}`}>
      <Rabisco formas={formas} />
      {etapa >= 1 ? (
        <>
          <SvgText fontFamily="Kalam_400Regular" x={180} y={30} fontSize={22} fill={cor.tinta} textAnchor="middle">
            {r.topo}
          </SvgText>
          <SvgText fontFamily="Kalam_700Bold" x={r.rotuloX} y={106} fontSize={30} fill={cor.tinta} textAnchor="end">
            {r.rotulo}
          </SvgText>
          <SvgText fontFamily="Kalam_700Bold" x={x0} y={106} fontSize={30} fill={etapa >= 2 ? cor.erro : cor.tinta}>
            {r.errado}
          </SvgText>
        </>
      ) : null}
      {etapa >= 2 ? (
        <SvgText fontFamily="Inter_500Medium" x={(x0 + x1) / 2} y={134} fontSize={13} fill={cor.erro} textAnchor="middle">
          você escreveu
        </SvgText>
      ) : null}
      {etapa >= 3 ? (
        <>
          <SvgText fontFamily="Inter_500Medium" x={alvo} y={142} fontSize={13} fill={cor.primaria} textAnchor="middle">
            {r.seta}
          </SvgText>
          {r.certo ? (
            <SvgText fontFamily="Kalam_700Bold" x={alvo} y={110} fontSize={34} fill={cor.primaria} textAnchor="middle">
              {r.certo}
            </SvgText>
          ) : null}
          {r.fracao ? (
            <>
              <SvgText fontFamily="Kalam_700Bold" x={alvo} y={90} fontSize={26} fill={cor.primaria} textAnchor="middle">
                {r.fracao.cima}
              </SvgText>
              <SvgText fontFamily="Kalam_700Bold" x={alvo} y={124} fontSize={26} fill={cor.primaria} textAnchor="middle">
                {r.fracao.baixo}
              </SvgText>
            </>
          ) : null}
          <SvgText fontFamily="Kalam_400Regular" x={180} y={166} fontSize={20} fill={cor.texto2} textAnchor="middle">
            {r.regra}
          </SvgText>
        </>
      ) : null}
      {etapa >= 4 ? (
        <SvgText fontFamily="Kalam_700Bold" x={180} y={208} fontSize={24} fill={cor.tinta} textAnchor="middle">
          {r.final}
        </SvgText>
      ) : null}
    </Svg>
  );
}
