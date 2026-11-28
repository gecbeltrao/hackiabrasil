// Foto da resolução: o app envia a imagem, o backend manda para o Devin (OCR +
// onde o aluno errou) e o app consulta o resultado. O Devin roda em sessões
// assíncronas (pode levar minutos), por isso é envio + consulta, não uma chamada só.
//
//   POST /resolucao/foto   multipart: foto (jpeg), aluno_id, questao_id  -> { analise_id, status }
//   GET  /resolucao/{id}                                                  -> Analise
import { Platform } from 'react-native';

import { API_URL, type Lacuna } from './api';

export type StatusAnalise = 'processando' | 'pronta' | 'erro';

export interface PassoLido {
  n: number;
  texto: string; // o que o aluno escreveu nessa linha (transcrito pelo OCR)
  correto: boolean;
}

export interface Analise {
  analise_id: string;
  status: StatusAnalise;
  passos?: PassoLido[];
  erro?: { passo: number; descricao: string; lacuna: Lacuna | null } | null;
  mensagem?: string; // quando status = 'erro' (foto ilegível, Devin fora do ar…)
}

export interface EnviarFotoReq {
  aluno_id: string;
  questao_id: string;
  uri: string; // arquivo local (celular) ou blob/data URL (web)
}

// ---------- Cliente real ----------

async function enviarFotoReal(req: EnviarFotoReq): Promise<Analise> {
  const form = new FormData();
  form.append('aluno_id', req.aluno_id);
  form.append('questao_id', req.questao_id);
  if (Platform.OS === 'web') {
    const blob = await (await fetch(req.uri)).blob();
    form.append('foto', blob, 'resolucao.jpg');
  } else {
    // React Native aceita { uri, name, type } no FormData
    form.append('foto', { uri: req.uri, name: 'resolucao.jpg', type: 'image/jpeg' } as unknown as Blob);
  }
  const r = await fetch(`${API_URL}/resolucao/foto`, { method: 'POST', body: form });
  if (!r.ok) throw new Error(`/resolucao/foto falhou: ${r.status}`);
  return r.json();
}

async function consultarReal(analise_id: string): Promise<Analise> {
  const r = await fetch(`${API_URL}/resolucao/${analise_id}`);
  if (!r.ok) throw new Error(`/resolucao/${analise_id} falhou: ${r.status}`);
  return r.json();
}

export const apiFoto = { enviarFoto: enviarFotoReal, consultar: consultarReal };
