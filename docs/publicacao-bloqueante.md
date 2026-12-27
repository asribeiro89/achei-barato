# Publicação bloqueante — desenho (AB-02)

Problema (revisão GPT 6.3, 27/12/2026): a validação do Tamanduá e o
deploy do GitHub Pages eram fluxos independentes. A main não tinha
proteção nem check obrigatório, e o PR #9 integrou às 12:06:56 UTC
enquanto o job de validação só foi registrado às 12:07:01 UTC — ou
seja, publicou-se com a validação ainda pendente.

## Desenho atual

Um único workflow, `.github/workflows/publicar.yml`, com dois jobs
em cadeia:

1. **validar** (push na main e todo PR): roda todas as travas —
   preço verificado (AB-01), contrato do mascote (AB-03), testes de
   regressão, e a comparação byte a byte do HTML versionado com o
   gerado (AB-04). Ao final, gera o **manifesto sha256** de todos os
   arquivos da árvore e sobe a árvore inteira como artefato
   `site-validado-<sha>`.
2. **publicar** (só push na main, `needs: validar`): baixa o
   artefato, **reconfere o manifesto sha256** (hash do manifesto
   igual ao produzido na validação + `sha256sum -c` de cada arquivo)
   e publica no Pages exatamente esse artefato
   (`upload-pages-artifact` + `deploy-pages`).

Garantias:

- Validação falhou, foi cancelada ou não rodou → `publicar` não
  executa → **zero deploys**.
- Artefato substituído, arquivo alterado ou SHA de outro commit →
  o manifesto não confere → **zero deploys**.
- Sucesso → publica **uma vez**, e é o artefato validado, não uma
  reconstrução posterior.
- Alteração direta na main (sem PR) entra no mesmo pipeline, porque
  o gatilho é o push na branch de publicação.

## Pré-requisito fora do Git

A fonte do GitHub Pages precisa ser **GitHub Actions** (Settings →
Pages → Build and deployment → Source). O passo
`actions/configure-pages` tenta ativar isso no primeiro deploy; se
a conta exigir a troca manual, ela é o único passo fora deste
repositório. Enquanto a fonte for "Deploy from a branch", o job
`publicar` falha sem derrubar o site (a publicação por branch segue
ativa), mas o desenho só fica completo com a fonte em GitHub
Actions. A API do conector do Muse não tem escopo de
administração para trocar isso remotamente (a revisão do GPT já
havia registrado o 403 da API de proteção de branch pelo mesmo
motivo).

## Rollback

Reverter o merge que introduziu este workflow restaura o
`tamandua.yml` anterior e o comportamento antigo. Para a vitrine, o
rollback continua sendo o commit anterior da main (restaurar
`motor/ofertas.json`, `motor/verificacoes.json` e
`baixou-hoje.html` e deixar o pipeline validar e publicar).
