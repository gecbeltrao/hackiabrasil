import { router } from 'expo-router';
import { View } from 'react-native';

import { AppText, Button, Card, IconCircle, ListRow, Screen, Tag } from '@/components/ui';
import { demoAlert, demoClass, teacher, teacherClasses, totalTeacherStudents } from '@/data/demo';

export default function ProfessorHome() {
  return (
    <Screen edges={['top']} gap={16}>
      <View style={{ gap: 4, paddingTop: 8 }}>
        <AppText variant="display">Minhas turmas</AppText>
        <AppText tone="muted">
          {teacher.nome} · {teacherClasses.length} turmas · {totalTeacherStudents} alunos
        </AppText>
      </View>

      <Card variant="featured">
        <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' }}>
          <IconCircle name="notifications-active" tone="stuck" />
          <Tag label={`${demoAlert.pct}% da turma`} tone="stuck" />
        </View>
        <View style={{ gap: 4 }}>
          <AppText variant="title">{demoAlert.causa}</AppText>
          <AppText variant="bodySm" tone="muted">
            {demoClass.nome} · {demoAlert.acao}
          </AppText>
        </View>
        <Button label="Ver alerta e plano" icon="arrow-forward" onPress={() => router.push('/professor/diagnostico')} />
      </Card>

      {teacherClasses.map(c => (
        <ListRow
          key={c.id}
          icon="school"
          title={`${c.nome} · ${c.codigo}`}
          subtitle={`${c.alunos} alunos · ${c.assunto}`}
          onPress={c.id === demoClass.id ? () => router.push('/professor/alunos') : undefined}
        />
      ))}
    </Screen>
  );
}
