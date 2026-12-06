# Pipeline de integração e implantação contínuas para uma aplicação Django REST Framework

**Disciplina:** Manutenção de Software, UFERSA
**Data de referência:** 06/12/2026
**Equipe:** Andrews Ferreira de Paiva Silva; Antonio Andson de Oliveira Rocha; Sophia Hellen Pires da Silveira.
**Repositório avaliado:** [Sophiahellen02/Django-CI-CD-pipeline](https://github.com/Sophiahellen02/Django-CI-CD-pipeline)

## 1. Introdução

Este projeto aplica integração contínua (CI) e implantação contínua (CD) a uma aplicação Django REST Framework derivada de `lisa-ufersa/django-quickproject`. O pipeline automatiza verificações de qualidade, testes, análise estática e publicação de uma versão aprovada em uma máquina Linux remota. A versão publicada é identificada por seu SHA de commit e confirmada pelo endpoint `/health/`.

A solução combina GitHub Actions, pre-commit/Pylint, verificações Django, pytest com cobertura, um teste HTTP com Gunicorn, SonarQube Cloud e um runner self-hosted. Foram demonstradas falhas de qualidade e de teste que bloqueiam o CD, além de uma implantação inicial e uma atualização bem-sucedida.

## 2. Aplicação e tecnologias

A aplicação preserva a API de perfis do projeto-base e adiciona uma página inicial de acompanhamento da versão publicada. `GET /health/` retorna estado, mensagem e SHA; a página `/` mostra a versão ativa e verifica periodicamente se houve atualização. Também estão disponíveis as rotas de autenticação por token, esquema OpenAPI e Swagger.

O projeto usa Python 3.11 ou 3.12 (a CI usa Python 3.12), Django 5.2.20, Django REST Framework 3.16.1, drf-spectacular 0.28.0 e Gunicorn 23.0.0. As ferramentas de qualidade e teste incluem pre-commit 4.7.0, Pylint 3.3.9, pylint-django 2.8.0, pytest 8.4.2, pytest-django 4.14.0 e pytest-cov 6.3.0. A aplicação usa SQLite; o ambiente remoto foi uma VM Ubuntu 24.04 x64 no Killercoda, com Supervisor.

As configurações são fornecidas por variáveis de ambiente. O banco local não é versionado; no servidor, o arquivo SQLite persistente fica fora dos diretórios de release. A licença MIT da base foi mantida. Os arquivos principais estão em `config/`, `users/`, `tests/`, `.github/workflows/` e `scripts/`.

## 3. Arquitetura do pipeline

A CI roda em `ubuntu-latest` em três situações: pull request para `main`, push em `main` e acionamento manual (`workflow_dispatch`). As etapas obrigatórias são sequenciais:

1. instalar dependências;
2. executar pre-commit/Pylint;
3. rodar `manage.py check` e verificar migrações;
4. executar pytest e gerar relatórios JUnit e de cobertura;
5. iniciar Gunicorn e confirmar `/health/` com o SHA esperado;
6. autenticar no SonarQube Cloud por OIDC e aguardar o Quality Gate.

O job de deploy depende do sucesso da CI e só roda fora de pull requests quando a referência é `main`. Ele passa o SHA aprovado para o workflow reutilizável `cd.yml`, que usa um runner com os rótulos `self-hosted`, `Linux`, `X64` e `django-deploy`. O runner faz checkout do commit aprovado e chama `scripts/deploy.sh`.

Cada publicação ocupa uma pasta em `/opt/django-cicd/releases/<SHA>`. O script instala as dependências, verifica a aplicação, aplica migrações, atualiza o link `current`, reinicia Gunicorn pelo Supervisor e consulta `/health/` até confirmar o SHA. Se a inicialização ou o health check falhar, tenta restaurar a versão anterior disponível. A cópia do banco é preservada antes da migração; a recuperação da aplicação não reverte automaticamente mudanças no esquema do banco.

## 4. Qualidade, testes e SonarQube

O hook local e a CI usam o mesmo Pylint. A configuração ativa erros, erros fatais e aviso de variável não usada, excluindo migrações geradas. A CI gera `test-results.xml` e `coverage.xml` e os publica como artefatos mesmo quando uma etapa anterior falha.

Os 13 testes cobrem a resposta e o método HTTP de `/health/`, a página inicial, leitura e atualização de perfis, recusa de payload inválido e criação não permitida, contrato de CI/CD, uso do runner e SHA exato, rejeição de SHA inválido, esquema OpenAPI, Swagger e autenticação por token em banco novo.

A análise do SonarQube Cloud usa autenticação OIDC temporária. A organização e a chave do projeto são obtidas pela ação de autenticação, sem chave fixa ou token persistente no repositório. O Quality Gate é obrigatório e aguarda até 300 segundos. Na análise da `main` para o commit `7131e26`, o Quality Gate Sonar way passou. O painel registrou 89,2% de cobertura geral (83 linhas executáveis), 0,0% de duplicação, nota A e nenhuma issue de confiabilidade, segurança ou manutenibilidade. No recorte de código novo (*New Code*), o projeto também atingiu 100% de cobertura sobre as 9 novas linhas analisadas (acima do mínimo de 80% exigido pelo perfil *Sonar way*), 0,0% de duplicação e nenhuma nova ocorrência (*issue*). A cobertura geral do SonarQube difere ligeiramente dos 93% registrados pelo `pytest-cov` porque o scanner considera apenas os caminhos definidos em `sonar.sources` e exclui arquivos de teste e módulos `__init__.py` ambíguos. Os dois avisos informativos (*analysis warnings*) exibidos no cabeçalho do painel referem-se à importação do relatório de cobertura e à configuração de metadados da análise, sem impactar o Quality Gate. Como não foram apontadas falhas de confiabilidade, segurança ou manutenibilidade (todas com classificação máxima A), o código encontra-se limpo e aderente às regras configuradas.

Na validação Linux em contêiner descartável com Python 3.12.16, instalação limpa e banco novo, passaram `pip check`, pre-commit/Pylint, verificações e migrações Django, os 13 testes, validação dos scripts, smoke test HTTP com Gunicorn e validação OpenAPI. A cobertura pytest foi 93%, incluindo módulos de teste; essa medida tem escopo diferente da cobertura reportada pelo SonarQube.

## 5. Ambiente de implantação

A VM foi preparada com `scripts/provision.sh`. O script instala Python, Git, curl, Supervisor e sudo; cria o usuário dedicado `github-runner`; prepara `/opt/django-cicd`; e restringe a permissão sudo desse usuário ao controle do serviço `django-cicd`. O runner foi registrado diretamente no repositório como `killercoda-django-1796565130`.

O deploy usa o secret `DJANGO_SECRET_KEY` e a variável `DJANGO_ALLOWED_HOSTS`. A sessão gratuita do Killercoda é temporária e pode exigir novo provisionamento e registro de runner. O script não promete rollback transacional do SQLite: uma restauração do código não desfaz migrações já aplicadas.

## 6. Cenários validados

Os quatro cenários abaixo foram executados no repositório de destino. Os pull requests de falha foram fechados sem merge, mantendo as alterações defeituosas fora da `main`.

| Cenário | Resultado | Execução |
| --- | --- | --- |
| Falha de qualidade, PR #2 | Pylint detectou E0602; pytest e CD foram ignorados | [47660507851](https://github.com/Sophiahellen02/Django-CI-CD-pipeline/actions/runs/47660507851) |
| Falha de teste, PR #3 | Pylint passou; pytest falhou; CD foi ignorado | [47662048131](https://github.com/Sophiahellen02/Django-CI-CD-pipeline/actions/runs/47662048131) |
| Implantação inicial na `main` | CI, Quality Gate e CD passaram; commit `7131e26fe2ef089d66944319cd22bda10d264356` foi implantado | [47657988040](https://github.com/Sophiahellen02/Django-CI-CD-pipeline/actions/runs/47657988040) |
| Atualização na `main` | Commit `3d57aea7aaab7a8d8300216e7b5a302d4438e4d1` implantado; a página detectou a mudança | [47659739502](https://github.com/Sophiahellen02/Django-CI-CD-pipeline/actions/runs/47659739502) |

Na implantação inicial, `/opt/django-cicd/current` apontou para a release do SHA `7131e26…`, o Supervisor mostrou `RUNNING` e a consulta a `/health/` retornou o mesmo SHA. O job de deploy dessa execução foi [146109162493](https://github.com/Sophiahellen02/Django-CI-CD-pipeline/actions/runs/47657988040/job/146109162493).

Na atualização, a mensagem publicada passou a ser “Versão 4 — atualização via CI/CD!”. A página recarregou ao detectar a mudança e exibiu os SHAs anterior e atual. O job de deploy foi [146114720160](https://github.com/Sophiahellen02/Django-CI-CD-pipeline/actions/runs/47659739502/job/146114720160). As evidências do servidor confirmaram o serviço ativo e a versão retornada pelo health check.

A primeira validação local na origem, em 03/12/2026, teve oito testes aprovados e cobertura pytest de 92%. Depois da migração, a validação no destino registrou 13 testes aprovados e 93% de cobertura em contêiner descartável. Esses números têm escopos diferentes e não devem ser tratados como a mesma métrica.

## 7. Decisões e limitações

O deploy separado da CI reduz a exposição do runner self-hosted a código de pull requests. Passar o SHA aprovado evita publicar uma revisão diferente daquela que passou pelos controles. O OIDC elimina o uso de token Sonar persistente; as credenciais de aplicação continuam protegidas como segredo e variável do repositório.

A solução é adequada à demonstração, com limites operacionais: o Killercoda é temporário; SQLite tem limites de concorrência e escala; a API de perfis herdada não exige autenticação para suas operações de leitura e alteração; a aplicação é servida por HTTP sem TLS; e o rollback não reverte migrações de banco. O conjunto de regras do Pylint é restrito e não cobre a maioria dos avisos de estilo. Além disso, reimplantar o mesmo SHA na mesma VM remove a pasta de release existente antes de recriá-la, o que pode comprometer a restauração se o processo falhar.

Como melhorias futuras, o relatório recomenda evitar a remoção da release ativa ao reimplantar o mesmo commit, exigir autenticação nas operações da API, ampliar gradualmente as regras do Pylint, adotar HTTPS e um banco servidor com estratégia de reversão, e manter um ambiente persistente com monitoramento.

## 8. Conclusão

Os quatro cenários demonstraram o comportamento esperado: falhas de qualidade e de teste impediram o CD; duas versões que passaram pela CI e pelo Quality Gate foram implantadas na `main` e verificadas por SHA no endpoint `/health/`. O projeto reúne evidências de controle de qualidade, rastreabilidade e publicação automatizada, dentro das limitações de ambiente temporário e banco SQLite descritas acima.

## Referências

- Chagas, José Ferdinandy Silva. *Projeto final: disciplina de Manutenção de Software*. UFERSA, 2026.
- [Django documentation 5.2](https://docs.djangoproject.com/en/5.2/).
- [GitHub Actions documentation](https://docs.github.com/actions).
- [Killercoda FAQ](https://killercoda.com/faq).
- [Projeto-base django-quickproject](https://github.com/lisa-ufersa/django-quickproject).
- [SonarQube Cloud documentation](https://docs.sonarsource.com/sonarqube-cloud/).
- [Sophiahellen02/Django-CI-CD-pipeline](https://github.com/Sophiahellen02/Django-CI-CD-pipeline).
