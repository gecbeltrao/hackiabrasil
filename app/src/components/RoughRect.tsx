import rough from 'roughjs';
import { useMemo } from 'react';
import Svg, { Path } from 'react-native-svg';

const gerador = rough.generator();

type Props = { width: number; height: number; stroke?: string; fill?: string; seed?: number };

/** Exemplo de desenho "à mão": rough.js gera os paths e o react-native-svg desenha. */
export function RoughRect({ width, height, stroke = '#222', fill, seed = 1 }: Props) {
  const paths = useMemo(() => {
    const forma = gerador.rectangle(4, 4, width - 8, height - 8, { stroke, fill, seed });
    return gerador.toPaths(forma);
  }, [width, height, stroke, fill, seed]);

  return (
    <Svg width={width} height={height}>
      {paths.map((p, i) => (
        <Path key={i} d={p.d} stroke={p.stroke} strokeWidth={p.strokeWidth} fill={p.fill ?? 'none'} />
      ))}
    </Svg>
  );
}
