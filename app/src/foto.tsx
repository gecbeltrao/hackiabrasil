// Botão de câmera abaixo das alternativas: o aluno fotografa a resolução no
// caderno, a foto vai para o backend (OCR + diagnóstico pelo Devin) e o
// resultado aparece aqui quando fica pronto, sem travar a questão.
import { MaterialIcons } from '@expo/vector-icons';
import { SaveFormat, ImageManipulator } from 'expo-image-manipulator';
import * as ImagePicker from 'expo-image-picker';
import { useEffect, useRef, useState } from 'react';
import { ActivityIndicator, Image, Platform, Pressable, Text, View } from 'react-native';

import { apiFoto, type Analise } from './api-foto';
import { cor, fonte } from './theme';
import { Caixinha, Cartao, Corpo, Rabiscado, Rotulo } from './ui';

const LARGURA_MAX = 1280; // suficiente para ler o caderno e leve para enviar
const INTERVALO_CONSULTA = 3000;

async function reduzir(asset: ImagePicker.ImagePickerAsset) {
  if (!asset.width || asset.width <= LARGURA_MAX) return asset.uri;
  try {
    const ctx = ImageManipulator.manipulate(asset.uri);
    ctx.resize({ width: LARGURA_MAX });
    const img = await ctx.renderAsync();
    const out = await img.saveAsync({ format: SaveFormat.JPEG, compress: 0.7 });
    return out.uri;
  } catch (e) {
    // Se reduzir falhar no aparelho, manda a original (a API aceita até 8 MB).
    console.warn('Não consegui reduzir a foto; enviando a original', e);
    return asset.uri;
  }
}

export function FotoResolucao({
  alunoId,
  questaoId,
  onAnalise,
}: {
  alunoId: string;
  questaoId: string;
  /** Avisa o id da análise para ir junto no /responder. */
  onAnalise?: (analiseId: string) => void;
}) {
  const [foto, setFoto] = useState<string | null>(null);
  const [analise, setAnalise] = useState<Analise | null>(null);
  const [enviando, setEnviando] = useState(false);
  const [aviso, setAviso] = useState<string | null>(null);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);

  // consulta o resultado enquanto estiver processando
  useEffect(() => {
    if (analise?.status !== 'processando') return;
    timer.current = setTimeout(async () => {
      try {
        setAnalise(await apiFoto.consultar(analise.analise_id));
      } catch {
        setAnalise({ ...analise }); // tenta de novo no próximo ciclo
      }
    }, INTERVALO_CONSULTA);
    return () => {
      if (timer.current) clearTimeout(timer.current);
    };
  }, [analise]);

  async function fotografar() {
    setAviso(null);
    if (Platform.OS !== 'web') {
      const perm = await ImagePicker.requestCameraPermissionsAsync();
      if (!perm.granted) {
        setAviso('Permita o acesso à câmera nas configurações do celular para enviar a foto.');
        return;
      }
    }
    const r = await ImagePicker.launchCameraAsync({ mediaTypes: ['images'], quality: 0.8 });
    if (r.canceled || !r.assets?.length) return;
    setEnviando(true);
    setAnalise(null);
    try {
      const uri = await reduzir(r.assets[0]);
      setFoto(uri);
      const a = await apiFoto.enviarFoto({ aluno_id: alunoId, questao_id: questaoId, uri });
      setAnalise(a);
      onAnalise?.(a.analise_id);
    } catch (e) {
      console.warn('Falha ao enviar a foto', e);
      const detalhe = e instanceof Error ? e.message : String(e);
      setAviso(`Não deu para enviar a foto. Confira a conexão e tente de novo. (${detalhe})`);
    } finally {
      setEnviando(false);
    }
  }

  return (
    <View style={{ gap: 12 }}>
      <Pressable onPress={fotografar} disabled={enviando} accessibilityRole="button" accessibilityLabel="Fotografar a resolução no caderno">
        <Rabiscado
          style={{ flexDirection: 'row', alignItems: 'center', gap: 14, paddingHorizontal: 16, paddingVertical: 14, minHeight: 64 }}
          traco={{ fundo: cor.branco, contorno: cor.primaria, espessura: 1.8, semente: 77 }}
        >
          <MaterialIcons name="photo-camera" size={30} color={cor.primaria} />
          <View style={{ flex: 1 }}>
            <Text style={{ fontFamily: fonte.titulo, fontSize: 19, color: cor.primaria }}>
              {foto ? 'Tirar outra foto' : 'Fotografar minha resolução'}
            </Text>
            <Text style={{ fontFamily: fonte.texto, fontSize: 14, color: cor.texto2 }}>A IA lê o seu caderno e mostra onde errou</Text>
          </View>
          {enviando ? <ActivityIndicator color={cor.primaria} /> : null}
        </Rabiscado>
      </Pressable>

      {aviso ? <Corpo style={{ color: cor.erro, fontSize: 15 }}>{aviso}</Corpo> : null}

      {foto ? (
        <Cartao tom="suave" style={{ gap: 12 }}>
          <View style={{ flexDirection: 'row', gap: 14, alignItems: 'center' }}>
            <Image source={{ uri: foto }} style={{ width: 72, height: 96, borderRadius: 4 }} accessibilityLabel="Foto da resolução" />
            <View style={{ flex: 1, gap: 4 }}>
              <Rotulo>Sua resolução</Rotulo>
              <StatusTexto analise={analise} enviando={enviando} />
            </View>
          </View>
          {analise?.status === 'pronta' && analise.passos ? <Leitura analise={analise} /> : null}
        </Cartao>
      ) : null}
    </View>
  );
}

function StatusTexto({ analise, enviando }: { analise: Analise | null; enviando: boolean }) {
  const t = enviando
    ? 'Enviando a foto…'
    : analise?.status === 'processando'
      ? 'A IA está lendo o seu caderno. Pode continuar respondendo.'
      : analise?.status === 'erro'
        ? (analise.mensagem ?? 'Não consegui ler a foto. Tente com mais luz e o caderno reto.')
        : analise?.status === 'pronta'
          ? analise.erro
            ? `Encontrei onde mudou o caminho: passo ${analise.erro.passo}.`
            : 'Todos os passos estão certos.'
          : '';
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
      {analise?.status === 'processando' ? <ActivityIndicator size="small" color={cor.primaria} /> : null}
      <Corpo style={{ flex: 1, fontSize: 15, color: analise?.status === 'erro' ? cor.erro : cor.texto }}>{t}</Corpo>
    </View>
  );
}

function Leitura({ analise }: { analise: Analise }) {
  return (
    <View style={{ gap: 8 }}>
      {analise.passos!.map((p) => (
        <Caixinha key={p.n}>
          <MaterialIcons name={p.correto ? 'check' : 'close'} size={22} color={p.correto ? cor.certo : cor.erro} />
          <Text
            style={{
              flex: 1,
              fontFamily: fonte.mono,
              fontSize: 19,
              color: p.correto ? cor.tinta : cor.erro,
              textDecorationLine: p.correto ? 'none' : 'line-through',
            }}
          >
            {p.texto}
          </Text>
        </Caixinha>
      ))}
      {analise.erro ? <Corpo style={{ color: cor.texto, fontSize: 16 }}>{analise.erro.descricao}</Corpo> : null}
    </View>
  );
}
