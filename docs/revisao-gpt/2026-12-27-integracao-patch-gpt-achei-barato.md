# Integração do patch do GPT — Achei Barato (etapa 7(e) da escada)

Data: 27/12/2026 · Executor: Muse · Decisão de Anderson: implementar todas as correções; o GPT corrigiu o código na etapa 7(d) e esta etapa integra o patch dele.
Pacote: `Reavaliacao-BVE-Achei-Barato-2026-12-27` (`Achei-Barato.patch`, conferido em `~/workspace/revisao-gpt/patches-gpt/CONFERENCIA.md`: aplica e reverte limpo sobre a base).
Base: `065a7ee18dd857775d4a9f50be27063df8187ae7` (main pós PR #13)
PR de integração: [#14](https://github.com/asribeiro89/achei-barato/pull/14) — merge `d194f55c4f41684f211d5f32d856c53cc3aabe5e`
Rollback: reverter o merge do PR #14 (retorna à base `065a7ee1`).
Diff: 9 arquivos, +356/−173 — idêntico ao patch, sem alterações do Muse.

## Por item
- **AB-01** — verificação no **mesmo dia civil** (America/Sao_Paulo) da edição: `validar_ofertas.py` rejeita verificação de outro dia, horário/edição futuros e IDs duplicados; centavos sem ponto flutuante; `gerar.py` gera a partir dos dados validados em memória; `registrar_verificacoes.py` valida antes da troca atômica e preserva a evidência de produtos retirados da vitrine.
- **AB-02** — `publicar.yml` empacota só os caminhos públicos do commit validado em `artifact.tar`, valida o hash do pacote inteiro, a identidade do commit (`get-tar-commit-id`) e a revisão atual da main, exige fonte `workflow` e publica o mesmo artefato sem reconstrução. Lista explícita de arquivos públicos em `docs/publicacao-bloqueante.md` e `motor/README.md`. **Pendência administrativa fora do patch (inalterada, do dono):** selecionar GitHub Actions como fonte do Pages e tornar o check `validar` obrigatório na main.
- **AB-03** — `validar_tamandua.py` por tokens de classe; barra remoção/ocultação de marca e hero (`background-image:none`, `content:none`), preservando opacidade parcial. Novo `motor/testes/test_mascote.py`: regressões estáticas + navegador real a 390 e 1440 px (pseudoelementos e resultados de busca); o workflow roda o teste completo.
- **AB-04** — já ALCANÇOU na reavaliação; sem alteração. **AB-05** — só o ajuste de rollback do README (incluir `verificacoes.json`).

## Validação
- Local (árvore idêntica à branch): `validar_ofertas.py` OK sobre a vitrine real; `validar_tamandua.py` OK; `test_regressao.py` **19/19** (ontem 26/12 e 26/11 barrados, futuro barrado, 2001 barrado, duplicado barrado, queda falsa barrada); `test_busca_dom.mjs` 5/5; `test_mascote.py` **3/3** em Chrome real (for Testing 159) — segundo hero com classes extras barrado, `background-image:none`/`content:none` barrados, visibilidade a 390/1440 px OK; `gerar.py --out` + `cmp` byte a byte OK (33 ofertas); empacotamento AB-02 exercitado (`git archive` + `get-tar-commit-id`).
- CI: PR #14 run [52150150376](https://github.com/asribeiro89/achei-barato/actions/runs/52150150376) verde. Push na main run [52150288687](https://github.com/asribeiro89/achei-barato/actions/runs/52150288687): job `validar` **verde em todos os passos**; job `publicar` parou na conferência da fonte do Pages (`build_type` ainda `legacy`) — **fail-closed esperado** enquanto a pendência administrativa não é feita; o deploy legado do Pages (run 52150287323) concluiu e o site segue no ar com o conteúdo idêntico.
- Site ao vivo pós-merge (27/12/2026 ~15h12 -03): https://acheibaratohoje.com.br/baixou-hoje.html — "33 achados... Atualizado em 2026-12-27". Vitrine intacta, nenhum preço alterado.

## Impacto na rotina diária
A vitrine de hoje se sustenta: as 33 verificações registradas são de 27/12/2026. **A partir de 28/12, a rotina precisa registrar as verificações com a data do próprio dia antes de gerar** — verificação do dia anterior passa a barrar a geração (é a correção pedida no AB-01).
