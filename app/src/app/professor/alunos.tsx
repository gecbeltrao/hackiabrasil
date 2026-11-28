import { useState } from 'react';
import { View } from 'react-native';

import { AppText, ListRow, MasteryTag, Screen, SegmentedControl } from '@/components/ui';
import { countByStatus, demoClass, students } from '@/data/demo';

type Filtro = 'lacuna' | 'base' | 'todos';

export default function Alunos() {
  const [filtro, setFiltro] = useState<Filtro>('lacuna');
  const c = countByStatus('regra_sinais');
  const lista = students.filter(s =>
    filtro === 'todos' ? true : filtro === 'lacuna' ? s.mastery.regra_sinais === 'travado' : s.mastery.regra_sinais === 'dominado',
  );

  return (
    <Screen edges={['top']} gap={12}>
      <View style={{ gap: 4, paddingTop: 8, marginBottom: 4 }}>
        <AppText variant="display">Alunos</AppText>
        <AppText tone="muted">
          {demoClass.nome} · {students.length} alunos · regra de sinais
        </AppText>
      </View>

      <SegmentedControl
        value={filtro}
        onChange={setFiltro}
        options={[
          { value: 'lacuna', label: `Lacuna (${c.travado})` },
          { value: 'base', label: `Dominam (${c.dominado})` },
          { value: 'todos', label: `Todos (${students.length})` },
        ]}
      />

      {lista.map(s => (
        <ListRow
          key={s.id}
          title={s.apelido}
          subtitle={`Interesses: ${s.interesses.join(', ')}`}
          trailing={<MasteryTag value={s.mastery.regra_sinais} />}
        />
      ))}
    </Screen>
  );
}
