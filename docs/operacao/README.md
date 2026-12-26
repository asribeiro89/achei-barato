# Operação Achei Barato

Esqueleto replicável da operação diária, atualizado em 24/12/2026 quando o Muse assumiu as publicações e as tarefas do ChatGPT foram removidas.

- `operacao-diaria.md`: grade, canais, regras de conteúdo, links e verificação.
- `plano-crescimento.md`: diagnóstico, metas e testes semanais de crescimento.
- `plano-vendas.md`: funil de audiência para venda, alavancas e bloqueios.

Canais ativos: Instagram @__achei__barato__, Página do Facebook Acheibaratohoje e canal de WhatsApp Ofertas do Tamanduá. Pinterest fora do projeto desde 24/12/2026.

Segredos, IDs privados e a planilha de controle ficam fora do Git.

## Mascote no site

O Tamanduá oficial, de chapéu e camiseta amarelos e jardineira azul-marinho, aparece no hero da home e junto da marca nas demais páginas, pelo bloco Tamanduá da vitrine no `estilo.css`, usando `tamandua-busca.webp` e `tamandua.webp`. Regeneração de ofertas ou de páginas nunca pode remover esse bloco nem os assets; conferir o mascote no site ao vivo após cada publicação do motor.

Trava automática desde 24/12/2026: `motor/validar_tamandua.py` barra a regeneração antes de escrever ou publicar se o bloco do Tamanduá sair do `estilo.css`, se `tamandua.webp` ou `tamandua-busca.webp` sumirem ou deixarem de ser WebP válido, ou se a home e o Baixou Hoje perderem a referência ao CSS com marca e hero. O workflow `.github/workflows/tamandua.yml` repete a checagem em todo push na main e PR, regenerando a vitrine no CI. Atualização nenhuma pode quebrar o mascote em silêncio: ou ele está presente, ou a publicação para com erro claro.

Mascote uma única vez por página (26/12/2026): o Tamanduá do hero aparece só pelo `::after` do `estilo.css`. Página nenhuma pode embutir `<img>` de `tamandua.webp` ou `tamandua-busca.webp`: foi assim que a página de busca passou a mostrar dois Tamanduás sobrepostos, o `<img>` pequeno no canto e o do CSS grande atrás. A trava confere isso na home, no Baixou Hoje e na busca, exige cada asset referenciado exatamente 1 vez no `estilo.css` e fixa o SHA-256 dos assets aprovados em `HASHES_ESPERADOS`: trocar a arte do mascote exige conferir visualmente que há um único Tamanduá no padrão oficial e atualizar o hash no mesmo commit.
