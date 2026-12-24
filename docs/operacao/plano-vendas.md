# Achei Barato — plano de vendas

Objetivo definido por Anderson em 24/12/2026: transformar audiência em vendas. Seguidor é meio, venda é fim.

## Funil
Descoberta no Reel e no carrossel, visita ao perfil, toque no link da bio ou figurinha do Story, busca do produto na vitrine, clique na oferta, pedido na Shopee, comissão validada.

## Estado em 24/12/2026
22 seguidores no Instagram, visualizações de 4 a 13 por dia, zero toques no link registrados, 7 cliques na Shopee em 7 dias até 21/12 sem pedidos, vitrine sem atualização de ofertas desde 20/12 e aprovação comercial da Shopee não comprovada. Sem oferta atual e preço verificado, o funil quebra na vitrine.

## Alavancas
1. Vitrine viva todo dia. Oferta do dia verificada antes da janela das 20h, preço, frete e prazo conferidos, Baixou Hoje só com queda real.
2. Cada peça termina em um único passo de compra: figurinha VER MODELOS para a busca do produto, legenda com chamada para o primeiro link da bio, Facebook com link clicável.
3. Produto com intenção de compra: eletrodoméstico e calçado de ticket médio, busca alta e decisão por medida, voltagem e frete, onde a dica do Tamanduá destrava a compra.
4. Prova de economia: comparação de modelos e frete na peça, sem preço inventado e sem urgência falsa.
5. WhatsApp como canal de retorno: convite nos Stories, dica diária às 18h30 e, com aprovação comercial comprovada, oferta do dia com link rastreável.
6. Medir o funil inteiro na planilha: alcance, visitas, toques no link, cliques na Shopee por origem, pedidos e comissão validada. Revisão de segunda decide produto e formato pela venda, não só por seguidor.
7. Repetir o que vende: produto e ângulo com clique e pedido voltam em novo formato depois de 14 dias, respeitando a antirrepetição.

## Bloqueios a resolver
- Atualização diária da vitrine pelo Achei motor, parada desde 20/12.
- Comprovação da aprovação comercial da Shopee para liberar link comercial no WhatsApp e preço nas peças com segurança.

## Investigação dos bloqueios em 24/12/2026
- Vitrine: site no ar com 49 achados no Baixou Hoje, mas lote de ofertas parado desde 20/12/2026, último commit de ofertas do Achei motor em 20/12 e sem pasta .github no repo, ou seja, sem GitHub Actions. O gerador não foi encontrado nos repositórios de asribeiro89, inclusive arca-commerce, que é outro núcleo de afiliados em regime shadow, nem nos arquivos locais nem no Drive. Ele vive fora do Git, provavelmente em tarefa externa ou máquina local, e parou junto com a cota do ChatGPT. Falta Anderson apontar onde o motor roda ou autorizar reconstruir o gerador no Git para a vitrine voltar a atualizar todo dia.
- Shopee Afiliados: conta a.s.ribeiro ativa e aprovada no app, painel Criadores & Afiliados com performance de 23/12/2026, campanhas e renda, comissões a receber R$ 0,00 e sem pendência de pagamento exibida. Pendência encontrada: banner pedindo verificar as redes sociais para compartilhar produtos com a audiência. O banner não respondeu ao toque em segundo plano, então a verificação das redes continua pendente e deve ser concluída no app ou no affiliate.shopee.com.br cadastrando Instagram, Facebook e o site.

## Motor reconstruído e redes Shopee em 24/12/2026
- Motor da vitrine reconstruído no Git em motor/ (gerar.py, ofertas.json, README.md), branch motor-vitrine-20261224 e merge na main commit b350664, rollback commit anterior f024850. Baixou Hoje regenerado com as 49 ofertas do lote de 20/12, sem preço inventado, atualizado_em 2026-12-24. Atualização diária agendada no Muse às 9h antes da janela das 10h. Fonte automática da Shopee exige credencial fora do Git, alimentação pelo arquivo versionado com verificação diária.
- Redes na Shopee: Instagram @__achei__barato__ e site já cadastrados, sem selo verificado. Integração Instagram exige 1.000 seguidores, conta com 23. Facebook Acheibaratohoje não cadastrado, autorização bloqueada em segundo plano na troca de app, completar manualmente no app em 1 a 2 minutos.
