// Desenhos "à mão" com rough.js (só o gerador, sem DOM) + react-native-svg.
import rough from 'roughjs';
import Svg, { Circle, G, Path, Text as SvgText, TSpan } from 'react-native-svg';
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
// 4) a conta certa grifada. O roteiro é calculado da equação; a IA não desenha nada.

export interface Roteiro {
  topo: string; // linha de cima: o que se sabe
  rotulo: string; // começo da linha do meio
  rotuloX: number; // onde o rótulo termina
  errado: string; // o que o aluno escreveu
  seta: string; // rótulo da seta
  regra: string; // regra em letra menor
  final: string; // a conta certa, grifada
  certo?: string; // valor certo à direita (sinal e Δ)
  fracao?: { cima: string; baixo: string }; // fração à direita (divisão)
  resumo: string; // o quadro em texto, para leitor de tela
}

// ---- números com o sinal de menos tipográfico ----
const num = (n: number) => {
  const t = Number.isInteger(n) ? String(Math.abs(n)) : String(Math.abs(Math.round(n * 100) / 100)).replace('.', ',');
  return n < 0 ? `−${t}` : t;
};
// Raiz p/q: inteiro, decimal exato com até 2 casas (0,5) ou fração irredutível (10/3, −1/250).
const mdc = (x: number, y: number): number => (y ? mdc(y, x % y) : Math.abs(x));
const raizTexto = (p: number, q: number) => {
  const g = mdc(p, q) || 1;
  const [n, d] = q / g < 0 ? [-p / g, -q / g] : [p / g, q / g];
  if (d === 1) return num(n);
  if (Number.isInteger((n / d) * 100) && Math.abs(n / d) >= 0.01) return num(n / d);
  return `${num(n)}/${d}`;
};
const comSinal = (n: number) => (n < 0 ? num(n) : `+${num(n)}`);
const entreParenteses = (n: number) => (n < 0 ? `(${num(n)})` : num(n));

interface Equacao {
  a: number;
  b: number;
  c: number;
  v: string; // a incógnita (x, t…)
}

/** Lê a·v² + b·v + c da notação do SymPy (x**2 - 5*x + 6). Devolve null se não for isso. */
export function lerEquacao(expressao?: string): Equacao | null {
  if (!expressao) return null;
  const e = expressao.replace(/\s/g, '').replace(/−/g, '-').replace(/=0$/, '');
  const v = e.match(/[a-z]/)?.[0];
  if (!v || /[a-z]/.test(e.split(v).join(''))) return null; // só uma incógnita
  const coef = (s: string) => {
    const d = s.replace('*', '');
    return d === '' || d === '+' ? 1 : d === '-' ? -1 : Number(d);
  };
  let a = 0;
  let b = 0;
  let c = 0;
  const termos = e.match(/[+-]?[^+-]+/g) ?? [];
  if (termos.join('') !== e) return null; // sinal solto ou repetido ("x**2 +", "x**2+-5*x")
  for (const termo of termos) {
    // coeficiente: "", "+", "-", "3" ou "3*", nunca "*" sem dígito
    const quad = termo.match(new RegExp(`^([+-]?(?:\\d+\\*?)?)${v}\\*\\*2$`));
    const lin = termo.match(new RegExp(`^([+-]?(?:\\d+\\*?)?)${v}$`));
    if (quad) a += coef(quad[1]);
    else if (lin) b += coef(lin[1]);
    else if (/^[+-]?\d+$/.test(termo)) c += Number(termo);
    else return null;
  }
  if (!a || ![a, b, c].every(Number.isInteger)) return null;
  return { a, b, c, v };
}

/** Monta o roteiro do erro para a equação. null quando o erro não cabe nela (ex.: b = 0). */
export function montarRoteiro(lacuna: Lacuna, expressao?: string): Roteiro | null {
  const eq = lerEquacao(expressao);
  if (!eq) return null;
  const { a, b, c, v } = eq;
  const delta = b * b - 4 * a * c;
  if (delta < 0) return null;
  const raiz = Math.sqrt(delta);
  const exata = Number.isInteger(raiz);
  const rq = exata ? num(raiz) : `√${delta}`;
  const den = 2 * a;
  const cima = `${num(-b)} ± ${rq}`;
  let raizes = '';
  if (exata) {
    const r1 = raizTexto(-b + raiz, den);
    const r2 = raizTexto(-b - raiz, den);
    raizes = raiz === 0 ? r1 : `${r1} ou ${r2}`;
  }
  const d = entreParenteses(den); // a < 0 → "/(−2)"
  const solucao = `(${cima}) / ${d}`;
  const final = `${v} = ${solucao}${raizes ? ` → ${raizes}` : ''}`;
  const finalFala = `${v} = ${solucao}${raizes ? `, que dá ${raizes}` : ''}`;

  if (lacuna === 'sinal_menos_b') {
    if (b === 0) return null;
    return {
      topo: `b = ${num(b)}`,
      rotulo: '−b =',
      rotuloX: 176,
      errado: num(b),
      seta: 'oposto',
      certo: comSinal(-b),
      regra: `−(${comSinal(b)}) = ${comSinal(-b)}`,
      final,
      resumo: `Você escreveu −b = ${num(b)}, mas o oposto de ${num(b)} é ${comSinal(-b)}. Conta certa: ${finalFala}.`,
    };
  }
  if (lacuna === 'delta_sinal') {
    if (c === 0) return null;
    const m = -4 * a * c;
    const regra = `−4·${entreParenteses(a)}·${entreParenteses(c)} = ${comSinal(m)}`;
    return {
      topo: 'Δ = b² − 4·a·c',
      rotulo: '−4ac =',
      rotuloX: 150,
      errado: comSinal(-m),
      seta: a * c > 0 ? '− com + dá −' : '− com − dá +',
      certo: comSinal(m),
      regra,
      final: b === 0 ? `Δ = 0² ${m < 0 ? "−" : "+"} ${Math.abs(m)} = ${num(delta)}` : `Δ = ${b * b} ${m < 0 ? '−' : '+'} ${Math.abs(m)} = ${num(delta)}`,
      resumo: `Você escreveu −4ac = ${comSinal(-m)}, mas ${regra}. Conta certa: Δ = ${num(delta)}.`,
    };
  }
  // divide_so_raiz: com b = 0, "0 ± r/2" já é a resposta certa e não há erro a mostrar
  if (b === 0 || delta === 0) return null; // Δ = 0: não há ± para dividir
  return {
    topo: `${v} = (−b ± √Δ) / 2a`,
    rotulo: `${v} =`,
    rotuloX: 78,
    errado: `${num(-b)} ± ${rq}/${d}`,
    seta: `o ${num(den)} divide tudo`,
    fracao: { cima, baixo: num(den) },
    regra: exata ? `(${num(-b)} + ${rq})/${d}   e   (${num(-b)} − ${rq})/${d}` : `divida −b e √Δ por ${d}`,
    final,
    resumo: `Você escreveu ${num(-b)} ± ${rq}/${d}, dividindo só a raiz. O ${num(den)} divide o numerador inteiro: ${finalFala}.`,
  };
}

// Kalam ocupa ~0,52 da altura por caractere: encolhe a fonte até caber na largura.
const caber = (texto: string, base: number, largura: number) => Math.min(base, largura / Math.max(1, texto.length * 0.52));

export function QuadroErro({ roteiro: r, etapa, largura = 360 }: { roteiro: Roteiro; etapa: number; largura?: number }) {
  const W = 360;
  const H = 250;
  const alvo = 292; // centro do certo / da fração
  const x0 = r.rotuloX + 14; // início do errado
  const fsErrado = caber(r.errado, 30, alvo - 50 - x0);
  const x1 = x0 + r.errado.length * fsErrado * 0.52; // fim do errado
  const fsFracao = caber(r.fracao?.cima ?? '', 26, 104);
  const meiaBarra = Math.max(30, ((r.fracao?.cima.length ?? 0) * fsFracao * 0.52) / 2 + 8);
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
    etapa >= 3 &&
      r.fracao &&
      gerador.line(alvo - meiaBarra, 98, alvo + meiaBarra, 96, { stroke: cor.primaria, strokeWidth: 3, roughness: 0.8, seed: 16 }),
    // 4: marca-texto na conta certa
    etapa >= 4 && gerador.line(40, 214, 320, 214, { stroke: cor.marcaTexto, strokeWidth: 10, roughness: 1.5, seed: 15 }),
  ].filter(Boolean) as Forma[];
  return (
    <Svg width={largura} height={(largura / W) * H} viewBox={`0 0 ${W} ${H}`}>
      <Rabisco formas={formas} />
      {etapa >= 1 ? (
        <>
          <SvgText fontFamily="Kalam_400Regular" x={180} y={30} fontSize={caber(r.topo, 22, 330)} fill={cor.tinta} textAnchor="middle">
            {r.topo}
          </SvgText>
          <SvgText fontFamily="Kalam_700Bold" x={r.rotuloX} y={106} fontSize={30} fill={cor.tinta} textAnchor="end">
            {r.rotulo}
          </SvgText>
          <SvgText fontFamily="Kalam_700Bold" x={x0} y={106} fontSize={fsErrado} fill={etapa >= 2 ? cor.erro : cor.tinta}>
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
            <SvgText fontFamily="Kalam_700Bold" x={alvo} y={110} fontSize={caber(r.certo, 34, 96)} fill={cor.primaria} textAnchor="middle">
              {r.certo}
            </SvgText>
          ) : null}
          {r.fracao ? (
            <>
              <SvgText fontFamily="Kalam_700Bold" x={alvo} y={90} fontSize={fsFracao} fill={cor.primaria} textAnchor="middle">
                {r.fracao.cima}
              </SvgText>
              <SvgText fontFamily="Kalam_700Bold" x={alvo} y={124} fontSize={26} fill={cor.primaria} textAnchor="middle">
                {r.fracao.baixo}
              </SvgText>
            </>
          ) : null}
          <SvgText fontFamily="Kalam_400Regular" x={180} y={166} fontSize={caber(r.regra, 20, 330)} fill={cor.texto2} textAnchor="middle">
            {r.regra}
          </SvgText>
        </>
      ) : null}
      {etapa >= 4 ? (
        <SvgText fontFamily="Kalam_700Bold" x={180} y={208} fontSize={caber(r.final, 24, 320)} fill={cor.tinta} textAnchor="middle">
          {r.final}
        </SvgText>
      ) : null}
    </Svg>
  );
}

// Logo lacuna.AI: quadrados de caderno com uma peça faltando (a lacuna)
// e a peça certa chegando. Mesmo desenho de logo-lacuna.svg, sem o slogan.
export function LogoLacuna({ largura = 300 }: { largura?: number }) {
  const W = 600;
  const H = 170;
  return (
    <Svg width={largura} height={(largura / W) * H} viewBox={`36 40 ${W} ${H}`}>
      <G stroke={cor.tinta} strokeWidth={4} strokeLinejoin="round" strokeLinecap="round">
        <Path d="M46 62 L 112 60 L 114 126 L 48 128 Z" fill={cor.primaria} />
        <Path d="M122 60 L 188 62 L 186 128 L 120 126 Z" fill={cor.marcaTexto} />
        <Path d="M48 138 L 114 136 L 112 202 L 46 200 Z" fill={cor.branco} />
        <Path d="M60 160 C 70 154, 80 166, 92 158 M 60 178 C 74 172, 86 184, 100 176" fill="none" stroke={cor.texto2} strokeWidth={2.5} />
      </G>
      <Path d="M122 138 L 188 136 L 190 202 L 124 204 Z" fill="none" stroke={cor.erro} strokeWidth={3.5} strokeDasharray="9 7" strokeLinejoin="round" />
      <SvgText x={156} y={184} fontFamily="Kalam_700Bold" fontSize={40} fill={cor.erro} textAnchor="middle">
        ?
      </SvgText>
      {/* peça certa já girada 14° (sem transform: na web ele vira transform-origin inválido) */}
      <Path d="M213.5 74.5 L 264.5 85.2 L 253.8 136.1 L 202.9 125.5 Z" fill={cor.certo} stroke={cor.tinta} strokeWidth={4} strokeLinejoin="round" />
      <Path d="M220.8 103.2 L 228.1 115.3 L 251.4 96.4" fill="none" stroke={cor.branco} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" />
      <G fill="none" stroke={cor.primaria} strokeWidth={3.5} strokeLinecap="round" strokeLinejoin="round">
        <Path d="M232 148 C 230 172, 214 186, 196 186" />
        <Path d="M206 176 L 194 186 L 207 194" />
      </G>
      <Path d="M528 122 C 545 119, 572 123, 592 120" stroke={cor.marcaTexto} strokeWidth={46} strokeLinecap="round" fill="none" opacity={0.9} />
      <SvgText x={282} y={142} fontFamily="Kalam_700Bold" fontSize={74} fill={cor.tinta}>
        lacuna
        <TSpan fill={cor.erro}>.</TSpan>
        <TSpan fill={cor.primaria}>AI</TSpan>
      </SvgText>
      <Path d="M286 168 C 360 162, 500 170, 628 160" stroke={cor.primaria} strokeWidth={4} strokeLinecap="round" fill="none" />
      <Path d="M320 176 C 400 172, 500 176, 606 169" stroke={cor.primaria} strokeWidth={2} strokeLinecap="round" fill="none" opacity={0.6} />
    </Svg>
  );
}
