# Roteiro da apresentação presencial — 09/12/2026

Este roteiro acompanha o [relatório técnico](../relatorio/relatorio_tecnico.pdf). Os três integrantes apresentam uma parte do fluxo e se preparam para responder perguntas sobre o pipeline completo. As evidências abaixo são históricas, executadas no repositório de origem Andsonyz; configure e valide este destino antes da apresentação.

| Bloco | Responsável | Demonstração e explicação |
| --- | --- | --- |
| Aplicação e falhas controladas | Andrews Ferreira de Paiva Silva | Mostrar a origem `lisa-ufersa/django-quickproject` (`a59bd49`), a API `/users/` e a rota `/health/`. Abrir os PRs [Pylint](https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/pull/1) e [pytest](https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/pull/2), apontar as falhas e confirmar que o deploy não executou. |
| CI, testes e SonarQube | Antonio Andson de Oliveira Rocha | Abrir `.github/workflows/ci.yml`, `users/tests.py`, o [painel SonarQube](https://sonarcloud.io/summary/new_code?id=Andsonyz_Manutencao-de-Software-CI-CD&branch=main) e a [execução de CI aprovada](https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/actions/runs/47029000041). Explicar pre-commit/Pylint, pytest, cobertura, OIDC e Quality Gate; mostrar o PR [#3](https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/pull/3) e seu teste de regressão. |
| CD e ambiente remoto | Sophia Hellen Pires da Silveira | Mostrar `.github/workflows/cd.yml`, `scripts/provision.sh` e `scripts/deploy.sh`; identificar o runner `self-hosted, Linux, X64, django-deploy`. Explicar SHA aprovado, migração, Gunicorn/Supervisor, health check e limite do rollback do banco. Comparar as [implantações inicial](https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/actions/runs/47029000041) e [atualizada](https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/actions/runs/47103336425). |

## Sequência prática

1. Abrir o repositório privado e a execução do CI da `main`. Mostrar Pylint, pytest, Gunicorn e SonarQube aprovados antes do job de CD.
2. Mostrar os dois PRs de falha sem mesclá-los. No PR de Pylint, o pytest não roda; no PR de pytest, o Pylint passa e o teste falha. Em ambos o CD fica ignorado.
3. No GitHub, mostrar o runner online e o job de CD executado nele. No Killercoda, rodar `curl -fsS http://127.0.0.1:8000/health/` e comparar `version` ao SHA da execução.
4. Mostrar o PR de melhoria da rota `/health/`, seu CI e a nova execução na `main` (SHA `65c5a004`). Na sessão nova da apresentação, reexecutar o workflow manualmente e consultar `/health/` para mostrar a versão atual. Comparar com a execução inicial (`eeb2f8e5`).

## Preparação para o dia

- Iniciar uma sessão Ubuntu nova no Killercoda; o ambiente gratuito é descartável após cerca de uma hora.
- Repetir o provisionamento e registrar um runner novo com a label `django-deploy`. Conferir `Idle` no GitHub antes da apresentação.
- Manter abertas as URLs dos quatro cenários e o painel SonarQube. Guardar as evidências no relatório; a sessão temporária pode expirar.
- Revisar perguntas sobre `needs: ci`, seleção do SHA, segredos fora do código, cobertura, Quality Gate e limites do SQLite/rollback.

## Demonstração visual da atualização

Siga o [tutorial de visualização](../tutorial-visualizacao.md). Abra a prévia da porta 8000 em `/` ao lado do GitHub Actions e mantenha a guia aberta. Publique por PR uma alteração de mensagem e de cor do cartão, com os testes atualizados. Após o merge e o deploy aprovado, observe a página recarregar e mostrar os commits anterior e atual em “Atualização confirmada”. Compare o SHA completo em `/health/` com o da execução. Um PR com testes falhos mantém a versão publicada; a causa da falha aparece no GitHub Actions.
