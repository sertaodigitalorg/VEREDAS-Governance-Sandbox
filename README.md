# VEREDAS — TDG-02C

Preparação do sandbox autenticado, com dados sintéticos. Referências: [issue #45](https://github.com/sertaodigitalorg/VEREDAS/issues/45), [Edge #9](https://github.com/sertaodigitalorg/VEREDAS-Edge/pull/9) e commit `83f8e0aab25c5bdd46106f6b09cc2f2c89b6558e`. TDG-02 **PARTIAL**.

## Provisionamento

A consulta autenticada listou 22 repositórios na organização, cinco privados, sem sandbox apropriado identificado. A consulta nominal a `sertaodigitalorg/VEREDAS-Governance-Sandbox` retornou 404. A URL é proposta; o repositório remoto requer confirmação. O plano informado pela API é Free. O GitHub documenta Rulesets de branch em repositórios privados nos planos pagos aplicáveis, incluindo Team e Enterprise Cloud. A fila de merge em repositório privado de organização requer Enterprise Cloud. A fase de autenticação e emissão é separável da homologação da exigência, que requer um sandbox privado com a capacidade habilitada. [Rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) · [Fila de merge](https://docs.github.com/en/enterprise-cloud@latest/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue).

A organização possui uma instalação preexistente configurada para todos os repositórios. Verificar com o proprietário se o alcance herdado é aceitável antes de criar o sandbox nessa organização. A instalação preexistente fica fora do escopo de alterações e não será usada pelo adaptador.

Seed local: `main`, `integration` e `community` começam na mesma revisão contendo apenas este roteiro. Remoto, regras e App pendentes. No bootstrap remoto, criar as três refs antes de aplicar proteções. Depois disso, usar PRs sintéticos, bloqueio de exclusão e force push, histórico de merge commit, sem bypass e com exigência de check restrita a este repositório.

## GitHub App proposto

Nome proposto: **VEREDAS Governance Sandbox**, propriedade da organização escolhida. Visibilidade privada, instalação **Only select repositories**, selecionando somente o sandbox. App ID, slug e Installation ID serão verificados após o provisionamento. [Visibilidade](https://docs.github.com/en/apps/creating-github-apps/registering-a-github-app/making-a-github-app-public-or-private) · [Instalação seletiva](https://docs.github.com/en/apps/using-github-apps/installing-your-own-github-app).

| Permissão de repositório | Acesso | Uso |
| --- | --- | --- |
| Metadata | Read | Identidades do repositório e da instalação |
| Contents | Read | Commits, árvores e blobs da candidata fixada |
| Pull requests | Read | Origem, destino, revisão do PR e promoção anterior |
| Issues | Read | Apenas issues sintéticas no sandbox |
| Checks | Read and write | Emissão, consulta e atualização do resultado do App |

Sem permissões de organização, administração, escrita de conteúdo, aprovações ou merge. A pertença ao time do cenário será representada por fixtures sintéticas confiáveis. A criação e atualização de check runs requerem Checks write. A preferência é um Ruleset de repositório associado ao produtor App ID. Se a interface não oferecer o App com essas permissões, verificar o recurso disponível antes de ampliar acesso. [API de Checks](https://docs.github.com/en/rest/checks/runs).

## Adaptador, evidências e credenciais

1. Receber evento HTTPS `pull_request`, validar sua assinatura e conferir os IDs esperados de instalação e repositório. Deduplicar por identificador de entrega. Processar também mudanças de base e revisão via reconciliação autenticada. Usar `merge_group` somente se a avaliação da fila for autorizada e o plano a suportar.
2. Gerar token de instalação de curta duração com escopo do ID do sandbox. Ler e paginar os metadados oficiais, fixar base, head, árvore candidata e identidade do PR. Carregar somente dados da contribuição. O código do adaptador e o validador provêm de revisão previamente verificada.
3. Portar o núcleo de referência do Edge #9 no SHA indicado. O módulo atual restringe o nome do repositório ao Edge. No sandbox, injetar pela configuração confiável o ID e nome esperados, mantendo o contrato padrão do módulo. Adaptar as fontes de issues e Guardiões a fixtures do próprio sandbox. Derivar a revisão dos dados pela observação autenticada. O aceite independente do lote deve associar o responsável autorizado à árvore cumulativa, PR, base, head e registro de publicação.
4. Assinar a decisão, guardar a evidência integral em armazenamento privado de auditoria e verificar o payload recebido antes de emitir `Governança / candidata vigente`. O check referencia um identificador opaco de evidência e usa o commit da candidata avaliada segundo a estratégia suportada. Registrar App ID, check run ID, PR, revisão e hashes. O consumidor compara a avaliação com o estado corrente e processa atualizações de maneira ordenada por PR, recusando eventos insuficientes ou atrasados. Se o GitHub só vincular o check ao SHA, o registro assinado por si só é insuficiente para homologar a decisão no merge.

Materiais distintos: chave da identidade do App para assinar JWT, segredo de verificação do webhook e chave assimétrica para assinar evidências, cada um com escopo separado. Usar cofre gerenciado, operação de assinatura sem exportar a chave onde suportado, acesso por identidade de execução e rotação com janela de confiança definida. Tokens efêmeros ficam em memória. Material privado e dados de autenticação ficam fora do Git, do terminal, da issue e dos logs. Registrar apenas IDs, fingerprints públicas e eventos de rotação. [Tokens de instalação](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app) · [Proteção das chaves do App](https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/best-practices-for-creating-a-github-app).

## Aceite em etapas

| Etapa | Prova requerida |
| --- | --- |
| Isolamento | Repositório privado, App privado, instalação seletiva e consulta autenticada à lista de repositórios mostrando exclusivamente o sandbox |
| Avaliação autenticada | PR sintético válido, leitura de refs e metadados por token restrito e evidência verificável vinculada ao App e à candidata |
| Falha fechada | Fixtures locais para aceite ausente, identidade divergente, avaliação antiga, eventos atrasados, chave revogada e indisponibilidade da API |
| Continuidade | Registros sintéticos versionados e mesma publicação em community → integration → main, com verificação da árvore cumulativa |
| Exigência do GitHub | Configuração auditada exige o contexto e o produtor corretos. PR sintético em estado pendente ou reprovado permanece bloqueado; um PR autorizado aponta à avaliação atual |
| Decisão de merge | Com autorização específica e ambiente elegível, comprovar vínculo da exigência à candidata e à revisão corrente, usando dados sintéticos e evidência do GitHub. Se não for possível observar a garantia, manter PARTIAL |

Antes do provisionamento remoto, confirmar destino privado com capacidade de proteção, aceite do acesso herdado, administrador para registrar e instalar o App e cofre aprovado. Os quatro repositórios oficiais ficam fora de todas as configurações.
