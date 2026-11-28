// Carrega dados da API numa tela: { dados, erro, carregando, recarregar }.
// `deps` identificam o pedido; mudou, busca de novo (e recarregar() força).
import { useCallback, useEffect, useState } from 'react';

type Resultado<T> = { chave: string; dados: T | null; erro: string | null };

export function useApi<T>(buscar: (() => Promise<T>) | null, deps: unknown[]) {
  const [versao, setVersao] = useState(0);
  const chave = JSON.stringify([...deps, versao]);
  const [res, setRes] = useState<Resultado<T>>({ chave: '', dados: null, erro: null });

  useEffect(() => {
    if (!buscar) return;
    let vivo = true;
    buscar()
      .then((dados) => vivo && setRes({ chave, dados, erro: null }))
      .catch((e: unknown) => vivo && setRes({ chave, dados: null, erro: e instanceof Error ? e.message : String(e) }));
    return () => {
      vivo = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [chave]);

  const recarregar = useCallback(() => setVersao((v) => v + 1), []);
  const atual = res.chave === chave;
  return {
    dados: res.dados,
    erro: atual ? res.erro : null,
    carregando: !!buscar && !atual,
    recarregar,
  };
}
