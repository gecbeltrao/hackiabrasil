import { Tabs } from 'expo-router';

import { tabIcon, tabScreenOptions } from '@/components/navigation/tabOptions';

export default function ProfessorTabs() {
  return (
    <Tabs screenOptions={tabScreenOptions}>
      <Tabs.Screen name="index" options={{ title: 'Turmas', tabBarIcon: tabIcon('groups') }} />
      <Tabs.Screen name="diagnostico" options={{ title: 'Diagnóstico', tabBarIcon: tabIcon('insights') }} />
      <Tabs.Screen name="atividades" options={{ title: 'Atividades', tabBarIcon: tabIcon('assignment') }} />
      <Tabs.Screen name="alunos" options={{ title: 'Alunos', tabBarIcon: tabIcon('badge') }} />
    </Tabs>
  );
}
