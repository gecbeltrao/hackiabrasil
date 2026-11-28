import { View } from 'react-native';

import { AppText, Card, ProgressBar, Screen, Tag } from '@/components/ui';
import { countByStatus, demoAlert, demoClass, pct, prerequisites, students, topic } from '@/data/demo';

export default function Diagnostico() {
  return (
    <Screen edges={['top']} gap={16}>
      <View style={{ gap: 4, paddingTop: 8 }}>
        <AppText variant="display">Diagnóstico</AppText>
        <AppText tone="muted">
          {demoClass.nome} · {topic.nome} · {students.length} alunos
        </AppText>
      </View>

      <Card variant="featured">
        <Tag label="Alerta da IA" tone="stuck" />
        <AppText variant="title">{demoAlert.causa}</AppText>
        <Card variant="muted" padding={12}>
          <AppText variant="bodySm">{demoAlert.evidencia}</AppText>
        </Card>
        <AppText variant="bodySm" tone="muted">
          {demoAlert.acao} {demoAlert.pares}
        </AppText>
        <AppText variant="label">{demoAlert.monitores.map(m => m.apelido).join(' · ')}</AppText>
      </Card>

      <AppText variant="caption" tone="muted" style={{ marginTop: 8 }}>
        Pré-requisitos avaliados
      </AppText>
      {prerequisites.map(p => {
        const c = countByStatus(p.id);
        const lacuna = c.travado > 0;
        return (
          <Card key={p.id}>
            <View style={{ flexDirection: 'row', justifyContent: 'space-between', gap: 8 }}>
              <AppText variant="titleSm" style={{ flex: 1 }}>
                {p.nome}
              </AppText>
              <Tag label={lacuna ? 'Lacuna' : 'Base sólida'} tone={lacuna ? 'stuck' : 'mastered'} />
            </View>
            <ProgressBar value={c.dominado / students.length} />
            <AppText variant="bodySm" tone="muted">
              {c.dominado} de {students.length} dominam ({pct(c.dominado, students.length)}%)
              {c.travado ? ` · ${c.travado} com lacuna` : ''}
              {c.aprendendo ? ` · ${c.aprendendo} em aprendizagem` : ''}
            </AppText>
          </Card>
        );
      })}
    </Screen>
  );
}
