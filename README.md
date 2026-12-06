# Django CI/CD pipeline — Projeto Final

Aplicação Django/DRF com página que mostra a versão publicada e detecta atualizações automaticamente. O pipeline executa pre-commit/Pylint, checks Django, pytest/cobertura, teste HTTP Gunicorn e SonarQube. Após aprovação na `main`, implanta o commit exato em Linux por runner self-hosted.

> **Comece aqui: [TUTORIAL COMPLETO, clique a clique e comando por comando](docs/tutorial-visualizacao.md).** Mostra onde copiar tokens, onde colar comandos e quais textos trocar para ver uma atualização.

[Organização e migração](docs/migracao.md) · [Relatório PDF](docs/relatorio/relatorio_tecnico.pdf) · [Roteiro da apresentação](docs/apresentacao/roteiro.md)

## Executar no Windows

Requisitos: Git, Python 3.11/3.12 e Bash para os testes dos scripts (por exemplo via WSL). No PowerShell:

```powershell
git clone https://github.com/Sophiahellen02/Django-CI-CD-pipeline.git
cd Django-CI-CD-pipeline
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
$env:DJANGO_SECRET_KEY = 'chave-exclusiva-para-desenvolvimento-local'
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Se usar Python 3.11, troque `py -3.12` por `py -3.11`. Abra **http://127.0.0.1:8000/**. Ctrl+C encerra o servidor local.

| Endereço | Conteúdo |
| --- | --- |
| `/` | Página visual com consulta a cada três segundos |
| `/health/` | JSON com status, mensagem e commit completo |
| `/users/` | API original de perfis |
| `/swagger/` | Documentação interativa |
| `/schema/` | Esquema OpenAPI |

Localmente a versão é `dev`; no servidor o deploy define o SHA real. `.env.example` documenta as variáveis: o projeto lê o ambiente do processo e não carrega `.env` automaticamente. O banco é criado por `migrate`, sem dados pessoais versionados.

## Executar no Linux

```bash
git clone https://github.com/Sophiahellen02/Django-CI-CD-pipeline.git
cd Django-CI-CD-pipeline
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
export DJANGO_SECRET_KEY='chave-exclusiva-para-desenvolvimento-local'
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Use Python 3.11/3.12 para reproduzir o ambiente validado; o CI usa 3.12.

## Testar antes de enviar

No PowerShell, dentro do projeto:

```powershell
$env:PATH = (Resolve-Path .venv\Scripts).Path + [IO.Path]::PathSeparator + $env:PATH
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pre_commit run --all-files
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe -m pytest -q --junitxml=test-results.xml --cov=config --cov=users --cov-report=xml:coverage.xml
```

No Linux com a `.venv` ativada, use `python` no lugar de `.\.venv\Scripts\python.exe`. O teste HTTP com Gunicorn usa a porta 8765 e encerra o processo ao terminar:

```bash
bash scripts/smoke_linux.sh "$(git rev-parse HEAD)"
```

Os testes usam banco descartável. O artefato `test-results` do GitHub inclui JUnit e cobertura.

## Configurar GitHub e SonarQube no destino

**Configurações da conta não são copiadas por este PR.** Uma pessoa com administração do repositório deve preparar:

1. **Settings → Secrets and variables → Actions → Secrets → Repository secret:** `DJANGO_SECRET_KEY`. Gere o valor com `py -c "import secrets; print(secrets.token_urlsafe(48))"`. Não coloque em Variables, arquivos ou logs.
2. Na aba **Variables**, `DJANGO_ALLOWED_HOSTS`: `127.0.0.1,localhost` e o hostname exato da prévia Killercoda, sem protocolo/barra. Inicie execução nova após alterar o valor.
3. No SonarQube Cloud, importe **Sophiahellen02/Django-CI-CD-pipeline** pela integração GitHub, com acesso a este repositório. Configure análise por CI e autenticação OIDC; desative análise automática se habilitada. Não reutilize o projeto Sonar da origem.
4. Um administrador da organização SonarQube deve ativar **Secretless analysis for GitHub Actions**. O workflow usa `sonarqube-auth-action` com `id-token: write` para obter organização e project key. Nessa modalidade não exige `SONAR_TOKEN` persistente. O Quality Gate é obrigatório: falha de associação, autenticação ou qualidade impede deploy mesmo com pytest aprovado. Consulte o [guia oficial da ação](https://github.com/SonarSource/sonarqube-auth-action#quick-start).
5. Registre um runner **deste repositório**, Linux x64, com rótulos `self-hosted`, `Linux`, `X64`, `django-deploy`. O runner do repositório antigo não atende ao novo.

## Implantar no Killercoda

O [tutorial detalhado](docs/tutorial-visualizacao.md) mostra de onde copiar cada comando e token. Resumo numa VM nova:

```bash
# Como root no terminal da VM:
git clone https://github.com/Sophiahellen02/Django-CI-CD-pipeline.git
cd Django-CI-CD-pipeline
bash scripts/provision.sh
sudo -iu github-runner
cd /home/github-runner/actions-runner
```

Em **Settings → Actions → Runners → New self-hosted runner**, escolha Linux x64 e baixe/extraia os arquivos indicados nessa pasta. Como `github-runner`, registre com o token temporário dessa página e o rótulo `django-deploy`; execute `./run.sh` e deixe **Listening for Jobs**. Não configure o runner como root; o provisionamento precisa de root.

Abra **☰ → Traffic / Ports → Custom Ports → 8000 → Access** no Killercoda. Cadastre esse hostname na variável indicada acima. Em **Actions → CI and deploy → Run workflow**, selecione `main` e execute.

O deploy cria `/opt/django-cicd/releases/<SHA>`, instala dependências, migra `/opt/django-cicd/data/db.sqlite3`, troca `current`, inicia Gunicorn/Supervisor e confere o SHA por HTTP. Em falha de inicialização/saúde, restaura a release anterior quando disponível. Migrações não são revertidas automaticamente; o banco existente é copiado antes de migrar.

## Ver a mudança acontecendo

1. Mantenha `/` aberta na prévia da porta 8000 e crie uma branch local.
2. Troque `DEPLOY_MESSAGE` em `config/urls.py`, as duas expectativas em `users/tests.py` e a cor do cartão em `users/templates/deployment.html`.
3. Teste, envie e abra um PR. PR executa CI, sem deploy.
4. Após revisão e merge, acompanhe o pipeline da `main`. A página detecta o SHA, recarrega e mostra **Atualização confirmada**, com commits anterior e atual.

Veja os textos exatos no [passo 11 do tutorial](docs/tutorial-visualizacao.md#11-vs-code-apagar-e-substituir-estes-textos).

## Organização da entrega

```text
.github/workflows/      CI e CD
config/                 Configuração Django e rotas
users/                  Modelos, API, testes e template
tests/                  Verificações do pipeline e integração
scripts/                Provisionamento, deploy, execução e relatório
docs/
  tutorial-visualizacao.md  Guia completo
  migracao.md              Comparação e validação da transferência
  relatorio/               Markdown e PDF técnicos
  apresentacao/            Roteiro da equipe
```

Dependências e configurações permanecem na raiz para os comandos usuais de Python e Actions. Banco SQLite, ambientes virtuais, caches, credenciais e ferramentas pessoais de agentes ficam fora da entrega. A licença MIT original foi preservada.

## Relatório e evidências

O [relatório PDF](docs/relatorio/relatorio_tecnico.pdf) e seu [Markdown](docs/relatorio/relatorio_tecnico.md) documentam a validação neste repositório de destino. As evidências incluem as falhas controladas nas execuções [47660507851](https://github.com/Sophiahellen02/Django-CI-CD-pipeline/actions/runs/47660507851) e [47662048131](https://github.com/Sophiahellen02/Django-CI-CD-pipeline/actions/runs/47662048131), e os deploys aprovados nas execuções [47657988040](https://github.com/Sophiahellen02/Django-CI-CD-pipeline/actions/runs/47657988040) e [47659739502](https://github.com/Sophiahellen02/Django-CI-CD-pipeline/actions/runs/47659739502). O comando abaixo gera um PDF a partir do Markdown e sobrescreve o arquivo PDF atual:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-report.txt
.\.venv\Scripts\python.exe scripts/build_report.py
```

Apresentação presencial: **09/12/2026**. A VM Killercoda é temporária: uma sessão nova exige provisionamento, runner e hostname novos. Consulte [migração e validação](docs/migracao.md) para distinguir testes realizados das configurações externas pendentes.
