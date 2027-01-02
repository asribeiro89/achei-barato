# Achei motor reconstruído

Gerador replicável da vitrine, reconstruído no Git em 24/12/2026 depois que o motor externo parou em 20/12/2026.

## Como funciona
- `motor/ofertas.json` é a fonte versionada das ofertas: id da página `p/<id>.html`, título, categoria, preço, preço anterior, imagem, `verificado_em` e fonte.
- `motor/verificacoes.json` é o registro da verificação (preço em centavos, preço anterior em centavos, `verificado_em` e fonte por oferta). Depois de reverificar os preços na fonte e atualizar o JSON, rode `python3 motor/registrar_verificacoes.py` para registrar. Sem registro idêntico, a trava AB-01 barra a geração.
- `python3 motor/gerar.py` regenera `baixou-hoje.html` mantendo layout, navegação e domínio. Também acerta `p/<id>.html` das ofertas do dia quando o preço mudou e lista quais: versione junto, o CI barra se faltar. Não edite o HTML gerado à mão, edite o JSON e rode o motor. `python3 motor/gerar.py --out DIR` escreve em DIR (o CI usa para comparar byte a byte com o HTML versionado, AB-04).
- A atualização diária roda no Muse antes da janela das 10h: reverificar preços, atualizar o JSON com a data do dia, registrar a verificação, gerar, publicar no Git com rollback identificado e conferir o site no ar.
- Publicação: o pipeline `.github/workflows/publicar.yml` valida o pacote tar e seu SHA-256. Ative a fonte GitHub Actions no Pages e exija o check validar na main para bloquear publicações paralelas (AB-02; desenho em `docs/publicacao-bloqueante.md`). Testes de regressão: `python3 motor/testes/test_regressao.py` e `node motor/testes/test_busca_dom.mjs`.

## Regras
- Preço só com verificação, data e registro (`motor/validar_ofertas.py`): fonte obrigatória, `verificado_em` no mesmo dia de `atualizado_em` em São Paulo, nunca futuro, e "Baixou" só com queda real em centavos. Mudou o preço, a verificação anterior está invalidada. Sem verificação, manter a data antiga e não anunciar como oferta do dia.
- Nunca clicar no próprio link comissionado. Afiliado a.s.ribeiro.
- Sem segredos no Git. Não apagar `CNAME` nem `.nojekyll`.
- Rollback: commit anterior na main ou branch da atualização. Para voltar, restaurar `motor/ofertas.json`, `motor/verificacoes.json` e `baixou-hoje.html` do commit anterior e rodar o motor.

## Fonte de ofertas
A API automática da Shopee exige credencial que não está no Git. Enquanto isso, a alimentação é o arquivo versionado, preenchido na verificação diária das ofertas. Se uma credencial oficial for disponibilizada fora do Git, o motor pode ganhar um coletor sem mudar o formato do JSON.
- Trava do mascote: `motor/validar_tamandua.py` confere o bloco Tamanduá da vitrine no `estilo.css`, os assets `tamandua.webp` e `tamandua-busca.webp` e a referência ao CSS na home e no Baixou Hoje. O `gerar.py` roda essa validação antes de escrever qualquer arquivo e falha alto, sem publicar, se algo sumiu. Desde 27/12/2026 (AB-03) a trava também impõe o contrato completo do mascote: exatamente 1 hero por página coberta, assets do mascote referenciados só pelo `estilo.css` (nunca em HTML/JS nem como imagem de produto em `busca.json`), e nenhuma regra de CSS escondendo o mascote fora da exceção intencional da marca com hero de busca. O check roda no CI em `.github/workflows/publicar.yml` (job validar) a cada push na main e PR, incluindo regenerar a vitrine, revalidar e comparar o HTML byte a byte. Origem: regenerações de 19 e 20/12/2026 sobrescreveram o `estilo.css` e apagaram o mascote; em 26/12/2026 a busca duplicou o mascote com um `<img>` no hero.
