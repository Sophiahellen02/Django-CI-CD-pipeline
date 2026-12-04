# Projeto final: CI/CD de uma aplicação Django REST Framework

**Disciplina:** Manutenção de Software, UFERSA.  
**Data de referência:** 03/12/2026.  
**Equipe:** Andrews Ferreira de Paiva Silva; Antonio Andson de Oliveira Rocha; Sophia Hellen Pires da Silveira.
**Estado deste documento:** versão final após a validação dos quatro cenários exigidos.

## 1. Introdução

O projeto aplica integração contínua e implantação automatizada à evolução de uma API Django REST Framework. A execução dos controles antes da implantação reduz o risco de publicar defeitos. O objetivo é demonstrar um fluxo reprodutível com Pylint, pre-commit, pytest, SonarQube Cloud, GitHub Actions e um runner Linux próprio.

## 2. Ambiente e tecnologias

A base foi obtida do repositório `lisa-ufersa/django-quickproject`, commit `a59bd49`. A aplicação já possuía o projeto `config`, a app `users`, API de perfis, autenticação por token, SQLite e Swagger. O repositório da equipe é privado: https://github.com/Andsonyz/Manutencao-de-Software-CI-CD. O código mantém licença MIT. A versão local foi testada em Windows com Python 3.11; o CI usa Python 3.12 em Ubuntu hospedado pelo GitHub. O CD foi executado em uma VM Ubuntu 24.04 x64 do Killercoda.

Foram atualizados Django para 5.2.20, DRF para 3.16.1 e drf-spectacular para 0.28.0. As ferramentas de desenvolvimento são declaradas separadamente em `requirements-dev.txt`. O banco demonstrativo da origem deixou de ser versionado. Configurações sensíveis são recebidas por variáveis de ambiente.

## 3. Arquitetura do pipeline CI/CD

O fluxo começa em PR para `main`, push na `main` ou acionamento manual. O job de CI instala dependências, executa Pylint via pre-commit, verifica Django e migrações, roda pytest com cobertura, inicia Gunicorn para uma prova HTTP e submete o código ao SonarQube Cloud. O scanner espera o Quality Gate. O job de CD é chamado como workflow reutilizável somente quando o CI aprova e o evento corresponde à `main`; ele usa o SHA aprovado. PRs não chegam ao runner de implantação.

Fluxo: GitHub push/PR → GitHub-hosted CI → pre-commit/Pylint → checks Django → pytest/cobertura → Gunicorn/HTTP → SonarQube/Quality Gate → condição de aprovação e branch → runner self-hosted → deploy → `/health/`.

## 4. Implementação da integração contínua

O hook de pre-commit usa `pylint-django`, analisa arquivos Python da aplicação e configurações e ignora migrações geradas. O perfil inicial habilita erros fatais, erros e aviso de variável não usada (`W0612`), permitindo uma falha didática explícita sem dispensar erros de execução detectáveis.

Os testes com pytest cobrem saúde da aplicação, versão publicada, listagem de perfis, atualização válida e recusa de atualização inválida. Há testes adicionais para a dependência entre CI/CD, seleção do runner e recusa de SHA inválido. O job exporta JUnit XML e cobertura XML.

A configuração `sonar-project.properties` define fontes, testes, cobertura e espera do Quality Gate por até 300 segundos. O projeto privado `Andsonyz_Manutencao-de-Software-CI-CD` foi criado na organização `andsonyz` e ligado ao GitHub. A análise automática foi desativada; o workflow usa autenticação OIDC temporária pela ação oficial `sonarqube-auth-action`, sem token persistente no GitHub. A primeira execução remota confirmou os controles anteriores ao Sonar, mas falhou nessa etapa antes de a conta ser configurada.

## 5. Implementação da implantação contínua

O workflow de CD aceita um SHA do CI e reserva um runner com labels `self-hosted`, `Linux`, `X64` e `django-deploy`. O script verifica que o checkout corresponde ao SHA, cria uma release isolada por commit, instala dependências em ambiente virtual, verifica Django, aplica migrações, atualiza o link da release ativa e inicia Gunicorn via Supervisor. O health check consulta HTTP e compara a versão retornada ao SHA esperado. Havendo falha de inicialização ou de saúde, o link anterior é restaurado quando disponível. O banco SQLite reside fora das releases; o script cria cópia antes de migrar um banco existente. A reversão automática de migração não é prometida.

Na VM Ubuntu 24.04, foram instalados Python, Git, curl e Supervisor; criado o usuário `github-runner` e instalados o script de inicialização e uma permissão `sudo` restrita ao processo `django-cicd`. O runner oficial foi registrado no repositório com a label `django-deploy`, instalado como serviço systemd e atualizado automaticamente pelo GitHub para a versão 2.338.2. O job de CD executou nesse runner nos dois pushes de código aprovados. Uma segunda VM recebeu um runner novo para validar o commit final de documentação. A sessão Killercoda é descartável e deve ser recriada para a apresentação.

Para reproduzir: clonar o repositório privado na VM, executar `sudo bash scripts/provision.sh`, seguir os comandos de download e verificação de hash exibidos em GitHub > Settings > Actions > Runners > New self-hosted runner, registrar o runner com a label `django-deploy` e instalar/iniciar `svc.sh` como serviço. No GitHub, configurar `DJANGO_SECRET_KEY` como secret e `DJANGO_ALLOWED_HOSTS` como variável; o SonarQube usa OIDC e dispensa token persistente. Um push na `main` aciona CI e CD. Conferir `curl -fsS http://127.0.0.1:8000/health/` na VM. O README apresenta os comandos e os cuidados de segurança em detalhe.

## 6. Testes e validação

Na validação local de 03/12/2026, `pytest` concluiu com **8 testes aprovados** e 92% de cobertura; pre-commit/Pylint, `manage.py check`, verificação de migrações, análise sintática Bash e actionlint passaram. Um teste para a mensagem nova de `/health/` falhou antes da alteração e passou após ela; a normalização LF dos scripts Bash foi verificada em um segundo worktree Windows.

A execução GitHub Actions https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/actions/runs/47027551590 aprovou instalação, Pylint, checks Django, pytest e a prova de Gunicorn/HTTP. O SonarQube falhou antes da criação do projeto e da configuração OIDC; o CD foi corretamente ignorado. Após a configuração, a execução https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/actions/runs/47029000041 aprovou CI, autenticação OIDC, análise SonarQube e Quality Gate, seguida de deploy bem-sucedido no runner `killercoda-django`. O painel https://sonarcloud.io/project/overview?id=Andsonyz_Manutencao-de-Software-CI-CD registrou Quality Gate aprovado, cobertura geral de 87,7% e duplicação de 0,0% na primeira análise completa.

O cenário 1 está no PR https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/pull/1: a execução https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/actions/runs/47026115958 registrou falha Pylint E0602, pytest ignorado e CD ignorado. O cenário 2 está no PR https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/pull/2: a execução https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/actions/runs/47025757319 registrou Pylint aprovado, pytest reprovado e CD ignorado. Os dois PRs permanecem como rascunhos, fora da `main`.

No cenário 3, a execução 47029000041 implantou `eeb2f8e51eff44d7f88be9269d430637e8e0e08c`. Na VM, `readlink -f /opt/django-cicd/current` apontou para essa release, o Supervisor indicou `RUNNING` e a consulta HTTP retornou `status=ok`, `message=Django CI/CD` e o mesmo SHA em `version`. No cenário 4, o PR https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/pull/3 corrigiu os métodos da rota de saúde e alterou sua mensagem; seu CI passou e o CD foi ignorado no PR. Após o merge, https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/actions/runs/47103336425 aprovou novamente CI e Quality Gate e implantou `65c5a004ac7a7e41b971f1676ea5b5df01e5a4e9` no mesmo runner. O script só retorna sucesso após confirmar por HTTP que `/health/` fornece `status=ok` e `version` igual ao SHA.

Após o encerramento da primeira sessão, a VM seguinte executou https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/actions/runs/47104622239, com CI e CD aprovados para o commit `467fd96335d6ec7969ad480b06e6c891a4f13b1a`. A release ativa foi conferida com `readlink`, o Supervisor mostrou `RUNNING` e a consulta HTTP direta retornou `status=ok`, `message=Django CI/CD atualizado` e `version=467fd96335d6ec7969ad480b06e6c891a4f13b1a`. Assim, a mensagem atualizada foi observada na VM, além do teste automatizado.

## 7. Decisões técnicas e discussão

O trabalho preserva a arquitetura da base e adiciona somente `/health/` para verificação objetiva da versão. Separar runners reduz a exposição do servidor de implantação aos PRs. O deploy trabalha com o SHA aprovado, evitando uma corrida com novos commits na `main`. O runner usa usuário dedicado e permissão `sudo` restrita ao controle da aplicação. A persistência do SQLite fora das releases evita perder os dados na troca de código, mas migrações de banco ainda exigem atenção em caso de rollback.

A separação entre teste e servidor relaciona-se à análise de impacto estudada na disciplina. O controle de versões e os logs sustentam rastreabilidade; testes de regressão e métricas de cobertura oferecem evidências complementares, sem demonstrar ausência de todos os defeitos.

Na primeira tentativa de CI, o SonarQube ainda não tinha projeto e a análise falhou, bloqueando CD. A integração OIDC corrigiu essa dependência sem armazenar um token permanente. O runner ficou temporariamente na fila enquanto o serviço atualizava automaticamente; após a atualização, aceitou o job e publicou a primeira release. Em um worktree Windows, o Git converteu scripts Bash para CRLF e um teste de implantação detectou o problema. A regra `*.sh text eol=lf` garante checkout com LF. Esses registros mostram como cada falha foi investigada antes de prosseguir.

## 8. Considerações finais

Os quatro cenários foram executados. Pylint e pytest bloquearam alterações defeituosas em PRs; duas execuções de código e uma de documentação na `main` passaram pelo SonarQube e pelo runner Linux, implantando a primeira versão, sua atualização e o relatório final. O trabalho demonstrou a importância da sequência de gates, da rastreabilidade por SHA e de testes de regressão. Como evolução, cabem um banco com migrações reversíveis, observabilidade contínua e ambiente de demonstração persistente.

## 9. Referências e anexos

- Enunciado da disciplina: `Projeto_Final_-_Manuteno.pdf`.
- Aulas e revisão de Manutenção de Software fornecidas pela disciplina.
- Tutoriais de CI e runner self-hosted fornecidos pela disciplina.
- Repositório-base: https://github.com/lisa-ufersa/django-quickproject.
- Repositório da equipe: https://github.com/Andsonyz/Manutencao-de-Software-CI-CD.
- Documentação Django: https://docs.djangoproject.com/en/5.2/.
- Documentação SonarQube Cloud: https://docs.sonarsource.com/sonarqube-cloud/.
- Documentação Killercoda: https://killercoda.com/faq.

Os workflows, scripts e instruções reproduzíveis estão no repositório da equipe. As URLs das quatro execuções, seus jobs e o registro da consulta HTTP acima constituem as evidências desta versão; o repositório privado requer acesso concedido pelo responsável para consulta externa.

Para conferir as evidências, abra em cada execução as etapas `Pylint via pre-commit`, `Tests and coverage`, `SonarQube Cloud analysis and quality gate` e `Deploy and verify`. Os jobs de CD são https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/actions/runs/47029000041/job/143989398311, https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/actions/runs/47103336425/job/144243241767 e https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/actions/runs/47104622239/job/144247774360. O comando `scripts/deploy.sh` só imprime `Deployed <SHA>` após a consulta HTTP confirmar a versão aprovada. O roteiro dos três integrantes está em `apresentacao/roteiro.md`.
