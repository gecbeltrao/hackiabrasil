import { View } from 'react-native';

import { AppText, Button, Card, ListRow, MasteryTag, ProgressBar, Screen, Tag } from '@/components/ui';
import { ana, anaGrade, demoActivity, demoClass, prerequisites, teacher, topic, topicProgress } from '@/data/demo';

export default function AlunoHome() {
  const progress = topicProgress(ana);
  return (
    <Screen edges={['top']} gap={16}>
      <View style={{ gap: 4, paddingTop: 8 }}>
        <AppText variant="display">Olá, {ana.apelido.split(' ')[0]}</AppText>
        <AppText tone="muted">
          {anaGrade} · {demoClass.nome}
        </AppText>
      </View>

      <Card variant="featured">
        <Tag label="Atividade da turma" />
        <View style={{ gap: 4 }}>
          <AppText variant="title">{topic.nome}</AppText>
          <AppText variant="bodySm" tone="muted">
            {demoActivity.totalQuestoes} questões · {teacher.nome}
          </AppText>
        </View>
        <View style={{ gap: 6 }}>
          <ProgressBar value={progress.pct / 100} />
          <AppText variant="bodySm" tone="muted">
            {progress.done} de {progress.total} pré-requisitos dominados
          </AppText>
        </View>
        <Button label="Começar" icon="arrow-forward" />
      </Card>

      <AppText variant="caption" tone="muted" style={{ marginTop: 8 }}>
        Pré-requisitos de {topic.nome}
      </AppText>
      {prerequisites.map(p => (
        <ListRow key={p.id} title={p.nome} subtitle={p.descricao} trailing={<MasteryTag value={ana.mastery[p.id]} />} />
      ))}
    </Screen>
  );
}
