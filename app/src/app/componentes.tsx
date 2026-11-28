import { useState } from 'react';
import { View } from 'react-native';

import {
  AnswerOption,
  AppText,
  Button,
  Card,
  IconCircle,
  Input,
  ListRow,
  MasteryTag,
  ProgressBar,
  Screen,
  SegmentedControl,
  StepHeader,
  Tag,
  type AnswerState,
} from '@/components/ui';
import { demoQuestion } from '@/data/demo';

/** Catálogo visual dos componentes base (tela de desenvolvimento). */
export default function Componentes() {
  const [mode, setMode] = useState<'livre' | 'turma'>('turma');
  const [picked, setPicked] = useState<string | null>(null);
  const [checked, setChecked] = useState(false);

  const stateFor = (letra: string, correta: boolean): AnswerState => {
    if (!checked) return picked === letra ? 'selected' : 'idle';
    if (correta) return 'correct';
    return picked === letra ? 'wrong' : 'idle';
  };

  return (
    <Screen header={<StepHeader title="Componentes" step={{ current: 2, total: 4 }} />} gap={24}>
      <Section title="Tipografia">
        <AppText variant="display">Display 28</AppText>
        <AppText variant="headline">Headline 22</AppText>
        <AppText variant="title">Title 18</AppText>
        <AppText variant="titleSm">Title small 16</AppText>
        <AppText>Body 15 — texto corrido do enunciado.</AppText>
        <AppText variant="bodySm" tone="muted">
          Body small 13 — metadados.
        </AppText>
        <AppText variant="caption" tone="muted">
          Caption 11
        </AppText>
        <AppText variant="math">{demoQuestion.equacaoBase}</AppText>
      </Section>

      <Section title="Botões">
        <Button label="Primário" icon="arrow-forward" />
        <Button label="Secundário" variant="secondary" />
        <Button label="Terciário" variant="tertiary" />
        <Button label="Carregando" loading />
      </Section>

      <Section title="Cards">
        <Card>
          <AppText variant="titleSm">Card padrão</AppText>
          <AppText variant="bodySm" tone="muted">
            Branco com borda de 1px.
          </AppText>
        </Card>
        <Card variant="featured">
          <Tag label="Em andamento" />
          <AppText variant="title">Card destaque</AppText>
          <ProgressBar value={0.5} />
        </Card>
        <Card variant="selected">
          <AppText variant="titleSm">Card selecionado</AppText>
        </Card>
        <Card variant="muted">
          <AppText variant="bodySm">Bloco interno (fórmula, rascunho, recado)</AppText>
        </Card>
      </Section>

      <Section title="Tags e ícones">
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
          <MasteryTag value="dominado" />
          <MasteryTag value="aprendendo" />
          <MasteryTag value="travado" />
          <Tag label="Erro" tone="error" />
          <Tag label="Neutra" tone="neutral" />
        </View>
        <View style={{ flexDirection: 'row', gap: 8 }}>
          <IconCircle name="lightbulb-outline" />
          <IconCircle name="sports-soccer" tone="primary" />
          <IconCircle name="play-arrow" tone="solid" />
          <IconCircle name="check" tone="mastered" />
          <IconCircle name="priority-high" tone="stuck" />
        </View>
      </Section>

      <Section title="Controles">
        <SegmentedControl
          value={mode}
          onChange={setMode}
          options={[
            { value: 'livre', label: 'Estudo livre' },
            { value: 'turma', label: 'Modo turma' },
          ]}
        />
        <Input label="Seu apelido" placeholder="Como quer ser chamado?" />
        <ListRow title="Regra de sinais" subtitle="−(−5) = +5" icon="functions" trailing={<MasteryTag value="travado" />} />
        <ListRow title="Abrir turma" subtitle="1º Ano A · 38 alunos" icon="groups" onPress={() => {}} />
      </Section>

      <Section title="Alternativas">
        <AppText>{demoQuestion.enunciado}</AppText>
        {demoQuestion.opcoes.map(o => (
          <AnswerOption
            key={o.letra}
            letter={o.letra}
            label={o.texto}
            state={stateFor(o.letra, o.correta)}
            disabled={checked}
            onPress={() => setPicked(o.letra)}
          />
        ))}
        <Button
          label={checked ? 'Tentar de novo' : 'Verificar resposta'}
          disabled={!picked}
          onPress={() => {
            if (checked) setPicked(null);
            setChecked(!checked);
          }}
        />
      </Section>
    </Screen>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <View style={{ gap: 12 }}>
      <AppText variant="caption" tone="muted">
        {title}
      </AppText>
      {children}
    </View>
  );
}
