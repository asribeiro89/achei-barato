# Correções da revisão GPT — Achei Barato (27/12/2026)

Anderson aprovou em 27/12/2026: "achei barato arrumar tudo".
Este documento registra o que foi corrigido, item a item, contra os
parâmetros de aceite de `~/workspace/revisao-gpt/vereditos-oficiais-6.3.md`
(rodada GPT-6.3 Astra Pro; histórico da rodada 6.2 em
`2026-12-27-revisao-6.2.md`). **Aguardando reavaliação do GPT** pela
escada combinada: Muse corrige e apresenta evidências → GPT
reavalia contra os parâmetros → Anderson valida.

## AB-01 · Preço verificado no código — CORRIGIDO
- Novo `motor/validar_ofertas.py`: toda oferta de `motor/ofertas.json`
  precisa de fonte não vazia, `verificado_em` válido em
  America/Sao_Paulo, não futuro e a no máximo 31 dias de
  `atualizado_em`; preço e preço anterior são comparados em centavos.
- Novo `motor/verificacoes.json` + `motor/registrar_verificacoes.py`:
  registro de verificação por oferta (preço em centavos, preço
  anterior em centavos, `verificado_em`, fonte). O gerador exige
  registro idêntico ao JSON: **mudou o preço sem registrar nova
  verificação, não gera**.
- "Baixou" só com queda real: `preco_anterior` ≤ `preco` barra a
  geração; o `card()` do gerador também só renderiza a alegação com
  queda real em centavos (defesa dupla).
- Contraprovas do GPT viraram testes em
  `motor/testes/test_regressao.py`: preço sem fonte, sem data,
  verificação de 2001, "queda" de R$ 179,92 sobre R$ 112,90 e preço
  alterado sem registro — todas barradas.

## AB-02 · Publicação bloqueante — CORRIGIDO (com 1 pré-requisito externo)
- O workflow independente `tamandua.yml` foi substituído por
  `.github/workflows/publicar.yml`: jobs `validar` → `publicar`
  (`needs`). O job de publicação baixa o artefato validado, confere
  o **manifesto sha256** da árvore e publica no Pages exatamente
  esse artefato (`deploy-pages`). Falha/cancelamento/ausência de
  validação, artefato substituído ou SHA divergente ⇒ zero deploys.
- Desenho completo em `docs/publicacao-bloqueante.md`.
- Pré-requisito fora do Git: a fonte do Pages precisa ser "GitHub
  Actions" (Settings → Pages). O `configure-pages` tenta ativar; a
  API do conector não tem escopo de administração (o próprio GPT
  registrou o 403 na rodada). Enquanto a fonte for "branch", o site
  segue no ar pela publicação antiga e o job `publicar` não assume.

## AB-03 · Contrato do mascote completo — CORRIGIDO
- Contrato registrado em `motor/validar_tamandua.py`: **uma**
  representação visível do Tamanduá por página, nunca cortado.
- Validador ampliado: exatamente 1 hero e 1 hero-box por página
  coberta; assets do mascote referenciados **só** pelo `estilo.css`
  (HTML ou JS com o nome do asset barra); regras de CSS que escondem
  o mascote do hero barra, e esconder a marca só é permitido na
  exceção intencional `body:has(.hero .search)`; `busca.json` não
  pode usar o mascote como imagem de item.
- Correção do defeito real: `buscar/index.html` não aceita mais
  `/tamandua-busca.webp` como imagem de produto, e o item
  `55568492536` em `busca.json` ficou sem imagem (era o mascote).
  O item continua encontrável na busca (é um guia), sem o mascote.
- Teste de DOM pós-JS: `motor/testes/test_busca_dom.mjs` executa o
  script real da busca com o `busca.json` versionado e garante que
  nenhum `<img>` criado pelo JS usa asset do mascote, em 390/1440px
  equivalentes (a renderização é a mesma; a conferência visual por
  largura segue como aceite manual quando houver Chromium).

## AB-04 · CI compara JSON × HTML byte a byte — CORRIGIDO
- `motor/gerar.py` ganhou `--out DIR`; o job `validar` regenera em
  diretório temporário e roda `cmp` contra o `baixou-hoje.html`
  versionado. Divergência (mudar só o JSON ou só o HTML) reprova.
- Teste de determinismo: duas gerações da mesma entrada produzem
  bytes idênticos, e o gerado confere com o versionado
  (`test_regressao.py`, classe TestAB04).

## AB-05 · AGENTS.md atualizado — CORRIGIDO
- `AGENTS.md` reescrito para o estado real: o motor vive **neste**
  repo (reconstruído em 24/12/2026), com estrutura, travas e regras.
- Atribuição corrigida: os hashes dos assets foram **fixados no
  PR #8**; o PR #6 introduziu a validação inicial do mascote.
- `motor/README.md` atualizado com as novas travas e o pipeline.

## Resultado da integração (27/12/2026)
- PR #12 mergeado na main: merge `b2b87409a37e52475410793ac39f3cd948d459c9`.
  Rollback: `df38f19f0271905237c2c0c2f7b6312c463b5121` (merge do PR #11).
- Pipeline no PR (run 52130520875): job `validar` verde.
- Pipeline na main (run 52130666962): `validar` verde (AB-01, AB-03,
  regressão, AB-04 byte a byte, manifesto) e `publicar` verde
  (artefato baixado, manifesto sha256 conferido, deploy-pages
  concluído). Pages segue `built`.
- Site ao vivo conferido após o merge (27/12/2026, ~12h33 -03):
  acheibaratohoje.com.br/baixou-hoje.html exibindo os 33 achados de
  2026-12-27 — vitrine intacta.
- Ressalva AB-02: a API do Pages ainda reporta `build_type: legacy`;
  o deploy do artefato validado pelo `publicar` ocorreu, mas a troca
  definitiva da fonte para "GitHub Actions" em Settings → Pages
  continua como passo manual registrado em
  `docs/publicacao-bloqueante.md`.
