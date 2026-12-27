# Publicação bloqueante · AB-02

Há duas configurações externas. Selecione **GitHub Actions** em Settings → Pages → Build and deployment → Source. Na proteção da main, exija o check **validar** do workflow Validar e publicar para integrar uma mudança. Sem essas configurações, ainda é possível haver publicação por branch ou integração sem aprovação do check. Alterar este YAML não desliga a rota antiga.

O job validar roda as travas, testa as páginas e compara a vitrine com a versão gerada. Depois confere o checkout e empacota apenas os caminhos públicos rastreados no commit validado. Ao adicionar um diretório público ou arquivo na raiz, atualize a lista de publicação. O pacote inclui CNAME e .nojekyll. O código do motor, a pasta .git e os documentos internos ficam fora.

O job publicar exige validar bem-sucedido e push na main. Baixa o mesmo artifact.tar da execução, confere a árvore externa, o SHA-256 de todo o tar e o commit indicado no arquivo. Consulta o Pages e a ponta da main antes de chamar deploy-pages sobre o mesmo artefato. Fonte legacy, revisão desatualizada ou falha de consulta interrompe esse job. A administração da fonte e da proteção da branch continua fora do workflow.

Para comprovar exclusividade, confira no GitHub uma execução em que a validação falha sem deploy e outra com uma só publicação para o SHA aprovado. Confirme a ausência do workflow paralelo de Pages por branch. Para reverter a vitrine, restaure motor/ofertas.json, motor/verificacoes.json e baixou-hoje.html da versão anterior em conjunto e passe pelas mesmas validações.
