# Achei motor reconstruído

Gerador replicável da vitrine, reconstruído no Git em 24/12/2026 depois que o motor externo parou em 20/12/2026.

## Como funciona
- `motor/ofertas.json` é a fonte versionada das ofertas: id da página `p/<id>.html`, título, categoria, preço, preço anterior, imagem, `verificado_em` e fonte.
- `python3 motor/gerar.py` regenera `baixou-hoje.html` mantendo layout, navegação e domínio. Não edite o HTML gerado à mão, edite o JSON e rode o motor.
- A atualização diária roda no Muse antes da janela das 10h: reverificar preços, atualizar o JSON com a data do dia, gerar, publicar no Git com rollback identificado e conferir o site no ar.

## Regras
- Preço só com verificação e data. Sem verificação, manter a data antiga e não anunciar como oferta do dia.
- Nunca clicar no próprio link comissionado. Afiliado a.s.ribeiro.
- Sem segredos no Git. Não apagar `CNAME` nem `.nojekyll`.
- Rollback: commit anterior na main ou branch da atualização. Para voltar, restaurar `motor/ofertas.json` e `baixou-hoje.html` do commit anterior e rodar o motor.

## Fonte de ofertas
A API automática da Shopee exige credencial que não está no Git. Enquanto isso, a alimentação é o arquivo versionado, preenchido na verificação diária das ofertas. Se uma credencial oficial for disponibilizada fora do Git, o motor pode ganhar um coletor sem mudar o formato do JSON.
- Trava do mascote: `motor/validar_tamandua.py` confere o bloco Tamanduá da vitrine no `estilo.css`, os assets `tamandua.webp` e `tamandua-busca.webp` e a referência ao CSS na home e no Baixou Hoje. O `gerar.py` roda essa validação antes de escrever qualquer arquivo e falha alto, sem publicar, se algo sumiu. O mesmo check roda no CI em `.github/workflows/tamandua.yml` a cada push na main e PR, incluindo regenerar a vitrine e revalidar. Origem: regenerações de 19 e 20/12/2026 sobrescreveram o `estilo.css` e apagaram o mascote.
