# Projeto Final - Manutenção de Software CI/CD

Aplicação DRF derivada de [lisa-ufersa/django-quickproject](https://github.com/lisa-ufersa/django-quickproject), commit de origem `a59bd49`. O foco é verificar qualidade, testes, análise SonarQube e implantação automática de um commit aprovado. A licença MIT original está preservada em `LICENSE`.

## Execução local (Windows PowerShell)

Requer Python 3.11 ou 3.12 e Git.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
$env:DJANGO_SECRET_KEY = 'chave-aleatoria-apenas-local'
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Acesse `http://127.0.0.1:8000/health/`; a resposta contém `status`, `message` e `version`. A API original está em `/users/`; a documentação OpenAPI está em `/swagger/`. Para verificar localmente:

```powershell
$env:PATH = (Resolve-Path .venv\Scripts).Path + [IO.Path]::PathSeparator + $env:PATH
.\.venv\Scripts\python.exe -m pre_commit run --all-files
.\.venv\Scripts\python.exe -m pytest -q --cov=config --cov=users --cov-report=xml:coverage.xml
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
```

No Linux, substitua `.venv\Scripts\python.exe` por `.venv/bin/python` e crie o ambiente com `python3 -m venv .venv`.

## CI no GitHub

O workflow `.github/workflows/ci.yml` usa `ubuntu-latest` em PRs para `main`, pushes na `main` e execução manual. Instala `requirements-dev.txt`, executa o hook Pylint, checks Django, pytest/cobertura e SonarQube Cloud. O projeto SonarQube privado está ligado a este repositório e usa análise **CI-based** com autenticação OIDC de curta duração (`sonarqube-auth-action`); o job precisa da permissão `id-token: write`, sem `SONAR_TOKEN` persistente. `sonar.qualitygate.wait=true` faz a etapa falhar se o Quality Gate reprovar ou não responder em até 300 segundos. O job de deploy exige sucesso completo do CI e só é chamado para a `main`, nunca para PR.

Antes da análise SonarQube, o CI inicia Gunicorn em `127.0.0.1:8765` e consulta `/health/` para conferir o SHA em execução. O script `scripts/smoke_linux.sh` encerra o processo ao terminar, inclusive em caso de falha.

O projeto privado `Andsonyz_Manutencao-de-Software-CI-CD` foi criado na organização SonarQube `andsonyz`, com análise automática desativada e análise pelo GitHub Actions. O arquivo `sonar-project.properties` define caminhos da análise e do relatório de cobertura. No GitHub, o secret `DJANGO_SECRET_KEY` foi gerado para a demonstração e a variável `DJANGO_ALLOWED_HOSTS` começa com `127.0.0.1,localhost`; acrescente o host da prévia Killercoda quando ele estiver disponível. Não use valores reais de produção nesse ambiente temporário.

O plano gratuito do SonarQube Cloud permite projeto privado pequeno e até cinco membros; confirme as condições da conta antes de apresentar. Para compartilhar o repositório privado com o professor, conceda acesso de leitura no GitHub.

## Preparação do Killercoda e runner

1. Abra uma sessão Ubuntu/Linux x64 no Killercoda. Clone este repositório privado por HTTPS usando autenticação interativa do GitHub (usuário e token pessoal temporário com leitura do repositório). Não coloque o token na URL, em arquivos ou no histórico do shell.
2. Entre no diretório clonado e execute `sudo bash scripts/provision.sh`. O script instala Python, Git, curl e Supervisor, cria `github-runner`, os diretórios da aplicação e uma permissão `sudo` limitada aos comandos do Supervisor para `django-cicd`. A aplicação usa `/opt/django-cicd/data/db.sqlite3`, fora de cada release.
3. No GitHub, abra **Settings > Actions > Runners > New self-hosted runner** e selecione Linux x64. Em `/home/github-runner/actions-runner`, execute como `github-runner` os comandos de download e verificação SHA-256 mostrados nessa página para a versão atual do runner. Registre-o para **este repositório** com nome identificável, label adicional `django-deploy` e diretório `_work`. O token de registro é temporário e deve ser usado apenas nessa VM.
4. No diretório do runner, instale e inicie o serviço com `sudo ./svc.sh install github-runner`, `sudo ./svc.sh start` e `sudo ./svc.sh status`. Confirme `Idle` em **Settings > Actions > Runners**. O runner oficial pode atualizar-se automaticamente antes de aceitar o primeiro job.
5. Em **Settings > Secrets and variables > Actions**, configure o secret `DJANGO_SECRET_KEY` com uma chave aleatória e a variável `DJANGO_ALLOWED_HOSTS` com `127.0.0.1,localhost` ou acrescente o host da prévia, se utilizado. O SonarQube Cloud já está integrado por OIDC ao projeto privado; em outra cópia do repositório, associe um projeto SonarQube Cloud antes de executar o pipeline.
6. Faça um push aprovado na `main` ou use **Actions > CI and deploy > Run workflow**. Aguarde CI e CD ficarem verdes. Na VM, execute `curl -fsS http://127.0.0.1:8000/health/` e compare `version` ao SHA do workflow. Consulte `sudo supervisorctl status django-cicd` se o serviço não responder.

O GitHub apresenta uma mensagem de aceite do GitHub Customer Agreement ao configurar o runner. Leia os termos antes de registrar a VM. Nunca versionar ou divulgar o token temporário.

O deploy obtém o SHA aprovado, instala dependências em uma release separada, executa `check` e `migrate`, troca o link `current`, inicia Gunicorn via Supervisor e consulta `/health/` até confirmar o mesmo SHA. A porta é 8000. O link anterior é restaurado quando a inicialização ou o health check falham; migrações de banco não são revertidas automaticamente. Uma cópia do banco é criada antes de cada migração que encontra banco existente.

A sessão gratuita do Killercoda dura até cerca de uma hora e pode desaparecer ao fechar a aba. Para a demonstração, abra uma sessão nova, repita o provisionamento e registre um runner novo. Preserve as URLs de execução do GitHub e as capturas fora da VM. Um runner offline deixa o job aguardando; os logs da execução indicam quando a VM recebeu o job.

## Evidências obrigatórias

1. PR com violação Pylint intencional: log do hook falhando e CD ausente.
2. PR com teste intencionalmente falho: Pylint aprovado, pytest reprovado e CD ausente.
3. Push na `main` com todos os controles aprovados: logs de CI, Quality Gate e CD, status do runner e resposta `/health/`.
4. Nova alteração pequena na mensagem da API, acompanhada de teste: novo SHA implantado e resposta atualizada.

Corrija as alterações provocadas para os cenários 1 e 2 antes da entrega. Registre data, commit, URL da execução e captura para cada cenário. O relatório técnico em PDF deve seguir as nove seções do enunciado e todos os integrantes devem conseguir explicar o fluxo na apresentação de 09/12/2026.

As quatro execuções verificadas estão no relatório final `relatorio/relatorio_tecnico.pdf`. A implantação inicial é a [execução 47029000041](https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/actions/runs/47029000041), e a atualização é a [execução 47103336425](https://github.com/Andsonyz/Manutencao-de-Software-CI-CD/actions/runs/47103336425). Para regenerar o PDF após editar o Markdown: `python -m pip install -r requirements-report.txt` e `python scripts/build_report.py`.
