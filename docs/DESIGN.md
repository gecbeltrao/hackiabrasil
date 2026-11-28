# Identidade visual — caderno rabiscado

Fonte da verdade em código: [`app/src/theme.ts`](../app/src/theme.ts) (cores e fontes)
e [`app/src/ui.tsx`](../app/src/ui.tsx) (componentes). Peças extras montadas com
essas ficam em [`app/src/ui-extra.tsx`](../app/src/ui-extra.tsx).

A ideia: o app parece o caderno do aluno. Papel quadriculado, caneta azul,
marca-texto amarelo, correção em vermelho, e tudo contornado à mão com rough.js.

## Cores (`cor` em theme.ts)

| Token | Hex | Uso |
|---|---|---|
| `fundo` | `#fbf8f1` | Papel |
| `grade` | `#dfe7f1` | Linhas do quadriculado |
| `primaria` | `#1f4fd1` | Caneta azul: botão principal, links, progresso |
| `tinta` / `texto` | `#1b1f3b` | Grafite: contornos e texto principal |
| `texto2` | `#5b6275` | Texto de apoio |
| `destaque` / `marcaTexto` | `#fff1a8` / `#ffe066` | Marca-texto: card principal, seleção, sublinhado do título |
| `cinza` | `#f3efe4` | Papel envelhecido: card secundário |
| `borda` | `#c9d3e3` | Contorno leve (linhas de lista, campos) |
| `erro` / `erroFundo` | `#d62828` / `#fde2e2` | Caneta vermelha: erro, lacuna |
| `certo` | `#2a9d55` | Visto verde: acerto, dominado |

## Tipografia (`fonte`)

- **Kalam** (letra de mão): títulos, botões, alternativas, contas (`Mono`), rótulos de campo.
- **Inter**: texto corrido e metadados.

## Componentes (ui.tsx)

| Componente | Quando usar |
|---|---|
| `Tela` | Toda tela: papel quadriculado, coluna de até 480px e `rodape` fixo |
| `Topo` | Voltar/fechar à esquerda, título ou etiqueta no centro |
| `Titulo` | Título da tela, com sublinhado de marca-texto |
| `Sobretitulo`, `Subtitulo`, `Rotulo`, `Corpo`, `Mono` | Hierarquia de texto |
| `Cartao` | `destaque` (marca-texto, 1 por tela), `suave`/`branco` (folha), `cinza` |
| `Bolha` | Ícone num círculo desenhado |
| `Caixinha` | Bloco interno: conta, fórmula, evidência |
| `Etiqueta` | Tag inclinada: `branco` (azul), `cinza`, `erro` |
| `BotaoPrimario` | Uma ação principal por tela, no rodapé |
| `BotaoTexto` | Ação secundária (`azul` sublinha) |
| `Alternativa` | Múltipla escolha: letra circulada, X vermelho ou visto verde |
| `Chip` | Seleção de interesses, filtros e opções liga/desliga |
| `Campo` | Entrada de texto; foco = traço azul mais grosso |
| `Progresso` | Traço de caneta sobre linha a lápis |

### Extras (ui-extra.tsx)

| Componente | Quando usar |
|---|---|
| `EtiquetaStatus` | Dominado (verde) · Aprendendo (azul) · Lacuna (vermelho) |
| `Linha` | Item de lista em folha branca com contorno à mão |
| `Numero` | Indicador grande do painel (ex.: 22 alunos) |
| `Opcao` | Escolha grande (perfil aluno/professora) |
| `Abas` | Navegação inferior no `rodape` da `Tela` (aluno e professora) |
| `BotaoIcone` | Botão redondo de ícone (notificações) |
| `Itens`, `Citacao`, `TituloCartao` | Lista com marcador, citação, título de card |

## Regras

- Um `Cartao tom="destaque"` por tela: é o que o olho deve ler primeiro.
- Um `BotaoPrimario` por tela, sempre no `rodape`.
- Estado nunca só por cor: ícone ou texto junto (✓, X, "Lacuna").
- Contas e fórmulas em `Mono` (Kalam), nunca em caixa alta.
- `semente` fixa no traço rough.js para o desenho não "tremer" a cada render.
- Sem emojis.
