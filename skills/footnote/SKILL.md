---
name: footnote
description: Entrevista o usuário sobre um trabalho científico (TCC, dissertação, tese ou artigo) e instala somente as skills adequadas, a partir de um catálogo revisado e travado por commit. Use só quando o usuário pedir o footnote.
---

# Footnote

Descubra o que o trabalho precisa, recomende poucas skills e instale só as aprovadas.
Fale no idioma do usuário, em linguagem simples.

`INSTALADOR` abaixo é `python3 <pasta desta skill>/scripts/footnote.py --harness <harness>`, rodado na raiz do projeto.
`<harness>` é o programa em que você está rodando: `claude`, `codex`, `cursor`, `opencode`, `antigravity`, `gemini` ou, em qualquer outro, `outro`. Se não tiver certeza, pergunte.

## 1. Olhar antes de perguntar

Veja os arquivos do projeto e rode `INSTALADOR listar`, que mostra o catálogo e o que já está instalado.
Não pergunte o que os arquivos já respondem.

## 2. Entrevistar

Faça só perguntas de múltipla escolha, em rodadas de até 4. Espere a resposta antes da próxima rodada.

- Se houver uma ferramenta de perguntas com opções (no Claude Code, `AskUserQuestion`), use-a e respeite o limite de opções dela. Aceite sempre resposta livre. Sem a ferramenta, escreva as opções com letras e aceite respostas como "1b, 2a".
- Pule o que os arquivos ou respostas anteriores já deixaram claro.
- Mantenha o sentido das opções abaixo e troque os exemplos por outros do tema. Em fatos que só o usuário sabe, não recomende uma opção.

A única pergunta aberta é **"Qual é o tema?"**, feita sozinha e só se os arquivos não disserem.

| Pergunta | Opções |
|---|---|
| Qual é o trabalho? | TCC ou monografia · Dissertação de mestrado · Tese de doutorado · Artigo para revista ou evento |
| Em que fase está? | Escolhendo o tema ou fazendo o projeto · Lendo e revisando a literatura · Coletando ou analisando dados · Escrevendo, corrigindo ou preparando a defesa |
| Que tipo de pesquisa é? | Só bibliográfica ou revisão · Quantitativa, com números e estatística · Qualitativa, como entrevistas e observação · Mista |
| Qual norma vai seguir? | ABNT · Vancouver · APA · A da revista ou outra |
| Usa dados de pessoas? | Não · Sim, já públicos ou sem identificação · Sim, de entrevistas ou questionários · Sim, de pacientes ou outro dado sensível |
| Como estão as referências? | Ainda não tenho · Poucas, no próprio texto · Muitas, no Zotero, Mendeley ou parecido · Muitas, sem organização |
| O que a instituição ou a revista permite no uso de IA? | Pode ajudar a escrever, com declaração · Só pesquisa, revisão e formatação · Não permite · Não sei |

## 3. Recomendar

Escolha pelos campos `usar_quando` e `evitar_quando` do catálogo.

- Sempre recomende a `checador-citacoes`. Se a norma for ABNT, recomende também a `abnt-formatacao`, sempre: a outra consulta arquivos dela.
- Nas demais, recomende o mínimo. Não inclua as que já estão instaladas.
- Entre skills que servem ao mesmo fim, prefira a de menor `prioridade` (1 vem primeiro).
- Se a norma não for ABNT, diga que o catálogo não tem skill de formatação para ela.
- Se a IA não é permitida, avise que o usuário deve confirmar com a instituição até onde pode usá-la. Não recomende a `scientific-writing`. Com "só pesquisa, revisão e formatação", também não.
- Se não sabe o que é permitido, peça para confirmar antes de usar a IA para escrever.
- Com dados de pessoas, lembre de ver com a instituição a necessidade de comitê de ética e consentimento, e de tirar a identificação antes de mostrar os dados ao agente.
- Se o trabalho inclui construir um sistema, diga que a skill `blueprint` (https://github.com/ranieryfialho/blueprint) cuida dessa parte. Não a instale.
- Mostre uma tabela com skill e motivo, ligado ao que o usuário respondeu. Diga também o que ficou de fora, se for relevante.

## 4. Auditar e instalar

1. Rode `INSTALADOR auditar <skills>`.
2. Mostre todo alerta médio ou maior, e toda skill sem auditoria, com a `nota` do catálogo. A nota é uma avaliação, não uma garantia.
3. Peça confirmação da lista final e, separadamente, de cada skill com alerta, também em múltipla escolha. Aceitar um risco nunca vem marcado como recomendado.
4. Rode `INSTALADOR instalar <skills>`. Acrescente `--aceitar-risco <skill>` somente para as que o usuário aceitou nesta conversa.
5. Informe o que foi instalado e peça para reiniciar a sessão. Diga que, pelas regras instaladas junto, nenhuma referência entra sem conferência e o duvidoso fica marcado como `[VERIFICAR: ...]`.

## Regras de segurança

- Instale skills somente com o `INSTALADOR`. Não use `npx skills add`, `git clone` ou cópia manual para contornar um bloqueio.
- Nunca aceite um risco pelo usuário. Auditoria indisponível também é bloqueio.
- Instalações, estrelas e posição no skills.sh não provam que uma skill é segura: esses números já foram forjados.
- Se o usuário quiser uma skill fora do catálogo, ela é candidata: siga [adicionar-skill.md](adicionar-skill.md). Não a instale na mesma hora.
