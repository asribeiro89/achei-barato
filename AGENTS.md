# Achei Barato — regras para IAs

Este repositório é o site acheibaratohoje.com.br (GitHub Pages) **e**
o motor que o gera. O "Achei motor" foi reconstruído **dentro daqui**
em 24/12/2026 (ver `motor/README.md`), depois que o motor externo
parou em 20/12/2026. Não trate este repo como "só saída publicada":
a fonte das ofertas e o gerador vivem em `motor/`.

## Estrutura

- `motor/ofertas.json` — fonte versionada das ofertas do dia.
- `motor/verificacoes.json` — registro de verificação: preço em
  centavos, preço anterior, `verificado_em` e fonte de cada oferta.
- `motor/gerar.py` — regenera `baixou-hoje.html` a partir do JSON e
  acerta `p/<id>.html` da oferta quando o preço mudou. Versione as
  páginas que ele listar na mesma PR: o CI barra se faltar.
- `motor/validar_ofertas.py` — trava AB-01: preço só publica
  vinculado a fonte + verificação fresca + registro; "queda" só com
  queda real.
- `motor/validar_tamandua.py` — trava do mascote e contrato AB-03:
  um Tamanduá visível por página, nunca cortado, assets com hash
  fixado.
- `motor/registrar_verificacoes.py` — registra a verificação do dia
  (rodar só depois de conferir os preços na fonte).
- `motor/testes/` — regressão das travas (`test_regressao.py` e
  `test_busca_dom.mjs`, DOM pós-JS da busca).
- `.github/workflows/publicar.yml` — pipeline único validar →
  publicar (AB-02, desenho em `docs/publicacao-bloqueante.md`).

## Regras

- Não edite HTML ou JSON gerado à mão: corrija no gerador e regenere.
  O CI compara o `baixou-hoje.html` versionado com o gerado, byte a
  byte (AB-04): divergência reprova.
- Preço sem verificação não entra. Mudou o preço, a verificação
  anterior está invalidada: reconfira na fonte e atualize o registro.
- Nunca clicar no próprio link comissionado. Afiliado a.s.ribeiro.
- Não apague `CNAME` nem `.nojekyll`: o domínio e o site dependem deles.
- Mascote: os hashes dos assets `tamandua.webp` e
  `tamandua-busca.webp` foram **fixados no PR #8** (a validação
  inicial do mascote entrou no PR #6). Trocar a arte exige conferir a
  nova e atualizar o hash no mesmo commit.
- Mudança visual vai em `estilo.css` e no gerador.
- Simples primeiro, cirúrgico, sem segredo no Git.
