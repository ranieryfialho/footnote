# Footnote

Skill para agentes de IA (Claude Code, Codex, Cursor, GitHub Copilot, OpenCode e outros) que prepara um trabalho científico: TCC, dissertação, tese ou artigo. Ela faz uma entrevista rápida, recomenda as skills adequadas e instala somente as que você aprovar. O padrão é ABNT.

As recomendações saem de um catálogo pequeno. Cada skill dele foi lida antes de entrar e está travada em um commit específico.

Para projetos de programação, use a [blueprint](https://github.com/ranieryfialho/blueprint). Se o trabalho inclui construir um sistema, dá para usar as duas na mesma pasta.

## Instalar

Na pasta do trabalho, rode o comando do programa que você usa.

Claude Code:

```bash
npx skills add ranieryfialho/footnote -a claude-code --copy
```

Codex, Cursor, GitHub Copilot, OpenCode, Gemini CLI, Antigravity e os demais que leem `.agents/skills`:

```bash
npx skills add ranieryfialho/footnote -a universal --copy
```

Você precisa de:

- Node.js 22.20 ou mais novo
- Python 3.10 ou mais novo (3.12 para a `statistical-analysis`)
- Git

Até agora, a skill só foi usada de ponta a ponta no Claude Code. Nos outros programas, a instalação segue a pasta padrão `.agents/skills`, mas o uso ainda não foi testado. Se algo falhar, abra uma [issue](https://github.com/ranieryfialho/footnote/issues).

## Usar

1. Abra uma sessão nova na pasta do trabalho e digite `/footnote`. No Codex, é `$footnote`. Se o seu programa não tiver esse atalho, peça "use a skill footnote".
2. Responda à entrevista, em múltipla escolha. Só o tema é pergunta aberta. Ela pula o que os arquivos já respondem.
3. Confira a lista recomendada e os alertas de segurança e aprove o que quiser.
4. Reinicie a sessão para carregar as skills instaladas.

No Claude Code, as skills vão para `.claude/skills/`. Nos demais, para `.agents/skills/`. O arquivo `footnote-lock.json`, em `.claude/` ou `.agents/`, registra o commit de cada uma e os alertas que você aceitou.

## Catálogo

| Skill | Quando é recomendada | Origem |
|---|---|---|
| `checador-citacoes` | Sempre: confere se cada referência existe e se citações e lista combinam | [kayquer/citacoes-abnt-skill](https://github.com/kayquer/citacoes-abnt-skill) |
| `abnt-formatacao` | Sempre que a norma for ABNT: estrutura, citações, referências e modelo em Word, com perfis de 50 instituições | [kayquer/citacoes-abnt-skill](https://github.com/kayquer/citacoes-abnt-skill) |
| `biblioteca-citacoes` | Há muitas referências para organizar | [kayquer/citacoes-abnt-skill](https://github.com/kayquer/citacoes-abnt-skill) |
| `literature-review` | Haverá revisão de literatura | [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) |
| `scientific-critical-thinking` | Definir o método, avaliar estudos ou preparar a defesa | [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) |
| `statistical-analysis` | Pesquisa quantitativa ou mista, do tamanho da amostra à análise | [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) |
| `scientific-writing` | Escrever ou revisar o texto, se a instituição permitir IA nisso | [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) |
| `grilling` | Há decisões em aberto, ou para treinar a defesa | [mattpocock/skills](https://github.com/mattpocock/skills) |

Os cuidados de cada skill estão no campo `nota` do [catálogo](skills/footnote/catalogo.json). Nenhuma delas substitui a conferência do orientador ou da biblioteca.

### Regras do trabalho

Com as skills vem o arquivo `footnote-trabalho.md`, que manda o agente:

- nunca inventar referência e marcar o que não conseguiu confirmar como `[VERIFICAR: ...]`;
- usar ABNT, com o manual da instituição acima da regra geral;
- não enviar texto inédito nem dados de participantes para serviços externos;
- respeitar o que a instituição permite no uso de IA.

Você pode editar esse arquivo: ele não é sobrescrito. No Claude Code, ele fica em `.claude/rules/`. Nos demais, fica em `.agents/`, e a `footnote` acrescenta um aviso ao fim do `AGENTS.md` (`GEMINI.md` no Gemini CLI) apontando para ele.

## Segurança

- **Versão travada:** o instalador baixa exatamente o commit revisado. Uma mudança no repositório original não chega ao seu trabalho sozinha.
- **Auditoria na hora:** antes de instalar, ele consulta as auditorias do [skills.sh](https://www.skills.sh). Se houver alerta, ou se não houver auditoria, a skill só entra com a sua aprovação. Hoje isso vale para todas as skills do catálogo.
- **Autor pouco conhecido:** as três skills de citações e ABNT são de um autor com pouca projeção, e duas ainda não têm auditoria. Elas entraram pela leitura completa do código.
- **Só o necessário:** geradores de imagem por IA paga e scripts sem uso ficam de fora.
- **Nada é sobrescrito:** se uma skill escolhida já existe no projeto, a instalação para sem alterar nada.

A revisão reduz o risco, mas não é garantia. As skills instaladas rodam com as mesmas permissões do agente.

## Manter o catálogo

Para adicionar ou atualizar uma skill, siga o [roteiro de revisão](skills/footnote/adicionar-skill.md).

O instalador também pode ser usado direto, na raiz do trabalho:

```bash
python3 .claude/skills/footnote/scripts/footnote.py listar
python3 .claude/skills/footnote/scripts/footnote.py auditar checador-citacoes
python3 .claude/skills/footnote/scripts/footnote.py instalar checador-citacoes
```

Fora do Claude Code, troque `.claude` por `.agents` e informe o programa antes do comando, como em `footnote.py --harness codex listar`. Os valores aceitos são `claude`, `codex`, `cursor`, `opencode`, `antigravity`, `gemini` e `outro`.

Se houver alerta e você decidir aceitá-lo, acrescente `--aceitar-risco <skill>` ao comando `instalar`.

## Licença

[MIT](LICENSE). As skills do catálogo não fazem parte deste repositório: cada uma é baixada da origem e segue a licença do próprio autor.
