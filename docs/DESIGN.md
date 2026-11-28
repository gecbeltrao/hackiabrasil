# Design System — AdaptIA

Fonte única de verdade visual do app. Os tokens em código ficam em
[`app/src/theme/tokens.ts`](../app/src/theme/tokens.ts); se este arquivo e o código
divergirem, corrija os dois juntos.

## Direção

Interface clara e técnica, na linha de Linear e Notion: **superfícies brancas com
borda de 1px**, hierarquia feita por tipografia e espaçamento, cor usada com
parcimônia. O conteúdo pedagógico (enunciado, raciocínio do aluno, diagnóstico)
é o protagonista.

Regras que valem para todas as telas:

- Card = fundo branco + borda `border` 1px. **Nunca** card pastel sem borda.
- Sombra só em camada flutuante (modal, bottom sheet, toast).
- Botão primário é azul `primary`. O azul-marinho `ink` é só para texto.
- No máximo **1 tag** por card.
- Sem emojis, sem gradientes, sem roxo/índigo.
- Apenas modo claro.

## Cores

| Token | Hex | Uso |
|---|---|---|
| `bg` | `#F8FBFF` | Fundo da página |
| `surface` | `#FFFFFF` | Cards, inputs, barras de navegação |
| `surfaceMuted` | `#F3F7FA` | Blocos internos de card (fórmula, rascunho, recado) |
| `border` | `#D7E2EA` | Borda padrão de card, input, divisor |
| `borderStrong` | `#B9CAD8` | Borda de controle em hover/press |
| `ink` | `#0F1E2E` | Texto principal |
| `inkMuted` | `#52657A` | Texto secundário, metadados |
| `inkSubtle` | `#8A9BA8` | Placeholder, desabilitado |
| `primary` | `#2F7FC1` | Botão primário, links, foco, progresso |
| `primaryPressed` | `#256BA3` | Botão primário pressionado |
| `primarySoft` | `#EAF5FF` | Fundo de tag, item selecionado (equivale ao tint `#B7E3FF` a ~25%) |
| `primaryBorder` | `#7CC8FF` | Borda de item selecionado / ativo |

### Cores de estado (só para status de aprendizagem e feedback)

| Token | Texto | Fundo | Borda | Uso |
|---|---|---|---|---|
| `mastered` | `#1F7A4D` | `#EEF8F2` | `#BFE3CF` | Pré-requisito dominado, resposta correta |
| `learning` | `#2F7FC1` | `#EAF5FF` | `#B7E3FF` | Em aprendizagem / em estudo |
| `stuck` | `#9A5B00` | `#FFF6E5` | `#F2D7A6` | Travado / lacuna identificada |
| `error` | `#BA1A1A` | `#FFF1F0` | `#F5C2BE` | Alternativa marcada errada |

Estado nunca é comunicado só por cor: sempre acompanha ícone e texto.

## Tipografia

Títulos em **Manrope**, corpo e controles em **Inter**.

| Token | Fonte | Tamanho / altura | Peso |
|---|---|---|---|
| `display` | Manrope | 28 / 36 (−0.02em) | 700 |
| `headline` | Manrope | 22 / 30 (−0.01em) | 700 |
| `title` | Manrope | 18 / 26 | 600 |
| `titleSm` | Manrope | 16 / 24 | 600 |
| `body` | Inter | 15 / 24 | 400 |
| `bodySm` | Inter | 13 / 20 | 400 |
| `label` | Inter | 13 / 18 | 500 |
| `caption` | Inter | 11 / 16 (+0.03em, caixa alta) | 600 |
| `math` | Manrope | 20 / 28 | 600 (fórmulas e alternativas) |

## Espaçamento, raios e toque

- Escala: `4, 8, 12, 16, 24, 32, 40`.
- Margem lateral da tela: `16`. Padding interno de card: `16` (compacto) ou `20` (destaque).
- Espaço entre cards: `12`; entre seções: `24`.
- Raios: card `16`, bloco interno `12`, botão e input `12`, tag e segmented `999`.
- Área de toque mínima `44px`.

## Componentes

### Card
Branco, borda 1px `border`, raio 16, padding 16. Variantes:
- **Destaque** (o card principal da tela): borda 1.5px `primary`, padding 20.
- **Selecionado**: fundo `primarySoft`, borda `primaryBorder`.
- **Estado** (dominado / em estudo / travado): card branco com ícone em círculo
  e tag usando as cores de estado; o fundo do card continua branco.

### Botões
| Variante | Fundo | Texto | Borda | Altura |
|---|---|---|---|---|
| Primário | `primary` | branco | — | 48 |
| Secundário | `surface` | `ink` | `border` (press: `borderStrong`) | 48 |
| Terciário | transparente | `primary` | — | 44 |

Raio 12, texto em `titleSm`. Um só primário por tela.

### Alternativa de resposta
Linha branca com borda, raio 12, altura 56, letra em círculo `surfaceMuted` à
esquerda e valor em `math`.
- Selecionada: fundo `primarySoft`, borda 1.5px `primary`, letra em círculo `primary`.
- Após verificar: correta usa `mastered`, errada usa `error`.

### Tag
Altura 24, raio 999, `caption` sem caixa alta, cores de estado ou `primarySoft`/`primary`.

### Input
Branco, borda `border`, raio 12, altura 48. Foco: borda `primary` + anel `primaryBorder` 30%.

### Segmented control (Estudo Livre / Modo Turma)
Trilho `surfaceMuted` com borda, raio 999; opção ativa branca com borda `border`.

### Barra de progresso
Trilho `border`, preenchimento `primary`, altura 6, raio 999.

### Navegação inferior
Fundo `surface`, borda superior `border`, ícone 22 + rótulo `caption` (sem caixa alta).
Ativo em `primary`.
- **Aluno:** Início · Atividades · Progresso · Perfil
- **Professor:** Turmas · Diagnóstico · Atividades · Alunos

### Cabeçalho de etapa
Botão voltar/fechar à esquerda, título ao centro e indicador `Passo X de N`
**gerado a partir da mesma lista de etapas** (nunca escrito à mão).

## Ícones
Material Symbols Outlined, traço 400, tamanho 20–22. Dentro de card, ícone em
círculo de 36–40px com fundo `surfaceMuted` ou cor de estado.
