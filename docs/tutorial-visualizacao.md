# Tutorial guiado: abrir a aplicação e ver uma mudança publicada

Este guia usa **Sophiahellen02/Django-CI-CD-pipeline**, cuja integração SonarQube deve ser configurada conforme o README. Siga na ordem. Cada etapa indica onde clicar, o que copiar e qual resultado esperar.

## Como usar este guia

| Quando aparecer | Onde fazer |
| --- | --- |
| **GitHub** | Site github.com, com uma conta que tenha acesso; configurações exigem administração |
| **Killercoda** | Terminal preto da página Ubuntu do Killercoda |
| **Windows** | Terminal PowerShell do seu computador |
| **VS Code** | Editor do projeto no seu computador |

Copie somente o conteúdo dos blocos de comandos, sem as crases. Não copie `root@ubuntu:~$` nem `github-runner@ubuntu:~$`: esses textos são o início da linha do terminal. Cole um bloco, pressione **Enter** e espere terminar. Se der erro, pare nesse passo.

**Não substitua textos dos comandos, exceto quando o guia mandar.** Nunca publique tokens no chat ou em commits.

Você primeiro colocará a versão atual no Killercoda. Depois fará uma pequena alteração no Windows e verá a página remota mudar sozinha.

## 1. GitHub: conferir acesso ao projeto

Este repositório está público na data da migração. Para cloná-lo, vá direto ao passo 2: normalmente o Git não pedirá usuário nem senha. Um colaborador pode usar sua própria conta; não precisa entrar na conta da Sophia.

**Somente se o repositório se tornar privado:** siga a criação do token abaixo. O exemplo pressupõe a proprietária `Sophiahellen02`; outra conta precisa ter acesso autorizado ao projeto.

O comando `git clone` pede uma senha, mas você deve informar um **token pessoal**, e não a senha normal da conta.

1. Abra [Criar token pessoal](https://github.com/settings/personal-access-tokens/new).
2. Conclua a confirmação da conta se o GitHub pedir.
3. Em **Token name**, digite `killercoda-leitura`.
4. Em **Expiration**, selecione **Custom** e uma data próxima, por exemplo amanhã.
5. Em **Resource owner**, selecione `Sophiahellen02`.
6. Em **Repository access**, marque **Only select repositories**.
7. Selecione `Django-CI-CD-pipeline`.
8. Em **Permissions**, adicione **Contents** com acesso **Read-only**. Em algumas telas, o caminho é **Add permissions → Repositories → Contents**.
9. Clique em **Generate token**.
10. Use o botão de copiar ao lado do valor gerado. Guarde-o temporariamente: você o colará no campo **Password** do passo 2.

Esse é o **token do clone**. O token do runner será outro, copiado no passo 4. [Referência oficial sobre tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens).

## 2. Killercoda: baixar o projeto

1. Abra [Ubuntu no Killercoda](https://killercoda.com/playgrounds/scenario/ubuntu).
2. Entre na conta se necessário e espere o terminal aparecer.
3. Clique dentro do terminal e execute:

```bash
whoami
```

**Deve aparecer:** `root`. Se aparecer `github-runner`, execute `exit` e depois `whoami` novamente.

Agora execute:

```bash
cd /root
git -c credential.helper= clone https://github.com/Sophiahellen02/Django-CI-CD-pipeline.git
```

Responda às perguntas, uma por vez:

| Pergunta no terminal | Resposta |
| --- | --- |
| `Username for 'https://github.com':` | Digite `Sophiahellen02` e pressione Enter |
| `Password for ...:` | Cole o token do passo 1 e pressione Enter |

**Nada aparece enquanto você cola o token. Isso é normal.** Não cole o token como um comando separado.

**Deve aparecer:** download concluído, sem `fatal`.

Se aparecer `destination path ... already exists`, não apague a pasta. Execute `cd /root/Django-CI-CD-pipeline` e `git status`. Se funcionar, o projeto já foi baixado; siga para o passo 3. Se não funcionar, pare e envie o erro, sem tokens.

## 3. Killercoda: preparar a máquina e trocar de usuário

Ainda como `root`, execute:

```bash
cd /root/Django-CI-CD-pipeline
bash scripts/provision.sh
```

Espere a instalação terminar. A verificação final deve informar `parsed OK` para `django-cicd-runner` e o terminal voltará a aceitar comandos.

O script cria o usuário `github-runner`, que executará o runner. Troque para ele:

```bash
sudo -iu github-runner
cd /home/github-runner/actions-runner
whoami
pwd
```

**Devem aparecer estes dois resultados:**

```text
github-runner
/home/github-runner/actions-runner
```

Se aparecer `root`, não execute `config.sh`: repita a troca de usuário. É isso que evita o erro **Must not run with sudo**.

## 4. GitHub e Killercoda: baixar e registrar o runner

### 4.1. Abrir a página correta no GitHub

1. Abra [Novo runner deste repositório](https://github.com/Sophiahellen02/Django-CI-CD-pipeline/settings/actions/runners/new).
2. Se aparecer a lista de runners, clique em **New self-hosted runner**.
3. Escolha **Linux** e arquitetura **x64**.
4. Mantenha essa página aberta.

### 4.2. Baixar os arquivos no Killercoda

No terminal, você deve continuar como `github-runner`, no diretório confirmado no passo 3. Execute:

```bash
ls config.sh run.sh
```

Se aparecerem os dois nomes, os arquivos já existem: vá ao passo 4.3.

Se aparecer `No such file or directory`, copie os comandos da seção **Download** da página do GitHub:

| Comando na página do GitHub | O que fazer |
| --- | --- |
| Começa com `mkdir` ou `cd` | Não copie: a pasta já foi preparada |
| Começa com `curl` e baixa `actions-runner-linux-x64...tar.gz` | Copie a linha completa, cole no Killercoda e execute |
| Faz a verificação com `sha256sum` | Copie a linha completa e execute; confira que o resultado termina em `OK` |
| Começa com `tar` e extrai o arquivo | Copie a linha completa e execute |

Os nomes e números devem vir da página do GitHub, pois ela fornece a versão atual. Não digite as reticências da tabela.

Execute `ls config.sh run.sh` novamente. Os dois arquivos devem aparecer.

### 4.3. Copiar o token do runner no GitHub

1. Na mesma página, procure **Configure**.
2. Localize o comando que começa com `./config.sh`.
3. Copie **somente o valor depois de `--token`**. Não copie `--token` nem espaços.

Esse token registra o runner e expira após uma hora. Se expirar, reabra a página para obter outro. [Referência oficial sobre registro](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/add-runners).

### 4.4. Informar o token no Killercoda

Copie o comando abaixo **exatamente como está**, sem trocar o texto entre aspas, e pressione Enter:

```bash
read -rsp 'Cole agora o token de registro e pressione Enter: ' RUNNER_TOKEN
```

**Agora** cole o token do passo 4.3 e pressione Enter. O terminal não mostrará os caracteres.

O texto entre aspas é apenas a instrução exibida na tela. Não coloque o token dentro dessas aspas.

Depois execute este bloco, sem substituir `$RUNNER_TOKEN`:

```bash
echo
./config.sh --url https://github.com/Sophiahellen02/Django-CI-CD-pipeline --token "$RUNNER_TOKEN" --name "killercoda-django-$(date +%s)" --labels django-deploy --work _work --unattended
unset RUNNER_TOKEN
```

**Resultado esperado:** registro concluído, sem erro vermelho.

Se aparecer **already configured**, o registro já existe. Não remova nem repita o registro: siga para o passo 5.

## 5. Killercoda: ligar o runner

No mesmo terminal, como `github-runner`, execute:

```bash
./run.sh
```

**Devem aparecer:**

```text
Connected to GitHub
Listening for Jobs
```

**Deixe esse terminal aberto. Não pressione Ctrl+C e não digite outros comandos nele.** Ele fica ocupado esperando trabalhos. Neste guia usamos `run.sh`; não inicie `svc.sh` ao mesmo tempo.

No GitHub, abra [Lista de runners](https://github.com/Sophiahellen02/Django-CI-CD-pipeline/settings/actions/runners).

1. Localize o runner novo. Os antigos podem continuar offline.
2. Confirme que o novo aparece conectado, **Idle** ou **Active**.
3. Clique nele e confira os rótulos `self-hosted`, `Linux`, `X64` e `django-deploy`.
4. Se faltar `django-deploy`, adicione esse texto pela edição de **Labels**. Reinicie `run.sh` somente se ele não receber trabalhos após a correção.

Se um job que estava na fila começar, deixe terminar. Vamos cadastrar o endereço e depois iniciar uma execução nova.

## 6. Killercoda: descobrir o endereço da aplicação

Faça isso pelos menus do navegador, sem interromper o runner:

1. Na página Ubuntu do Killercoda, clique em **☰**, no canto superior direito.
2. Clique em **Traffic / Ports**.
3. Em **Custom Ports**, apague o número do campo e digite `8000`.
4. Clique em **Access**.
5. Copie o endereço completo da barra do navegador e mantenha essa guia aberta.

Exemplo fictício do formato do endereço:

```text
https://exemplo-1-8000.saci.r.killercoda.com/
```

Se aparecer erro 400 ou a página não abrir ainda, siga: falta cadastrar esse endereço e executar o deploy.

## 7. GitHub: cadastrar o endereço e conferir a chave

### 7.1. Cadastrar o endereço

1. Abra [Secrets and variables → Actions](https://github.com/Sophiahellen02/Django-CI-CD-pipeline/settings/secrets/actions).
2. Clique na aba **Variables**.
3. Procure `DJANGO_ALLOWED_HOSTS` e clique no lápis para editar. Se não existir, clique em **New repository variable** e use `DJANGO_ALLOWED_HOSTS` no campo **Name**.
4. Pegue o endereço copiado no passo 6 e retire `https://` do começo e `/` do final.
5. No campo **Value**, escreva `127.0.0.1,localhost,` e acrescente o endereço sem essas partes, imediatamente depois da vírgula e sem espaços.

Usando o exemplo fictício, ficaria assim:

```text
127.0.0.1,localhost,exemplo-1-8000.saci.r.killercoda.com
```

**Troque somente `exemplo-1-8000.saci.r.killercoda.com` pelo hostname da sua VM.** Pode substituir endereços de VMs antigas, mantendo `127.0.0.1,localhost`.

6. Clique em **Save** ou **Add variable**.

### 7.2. Conferir a chave

1. Clique na aba **Secrets** e procure `DJANGO_SECRET_KEY`.
2. Se existir, deixe como está e siga para o passo 8. O GitHub não mostra o valor salvo; isso é normal.
3. Se não existir, abra o **PowerShell do Windows** e execute:

```powershell
py -c "import secrets; print(secrets.token_urlsafe(48))"
```

4. Copie somente o texto aleatório que apareceu.
5. No GitHub, clique em **New repository secret**.
6. Em **Name**, escreva `DJANGO_SECRET_KEY`.
7. Em **Secret**, cole o texto aleatório.
8. Clique em **Add secret**.

Antes do primeiro pipeline neste destino, uma pessoa administradora precisa importar o repositório no SonarQube Cloud, vincular o projeto pela integração GitHub, desativar análise automática se habilitada e ativar **Secretless analysis for GitHub Actions** nas configurações da organização SonarQube. Só depois a autenticação OIDC funcionará. Não é necessário criar `SONAR_TOKEN` persistente nessa modalidade. Veja a configuração no README e a [documentação da ação](https://github.com/SonarSource/sonarqube-auth-action#quick-start).

## 8. GitHub: executar o pipeline

1. Abra [Actions](https://github.com/Sophiahellen02/Django-CI-CD-pipeline/actions).
2. Clique em **CI and deploy**, na lista de workflows.
3. Clique em **Run workflow**.
4. Confirme a branch **main** e clique no botão verde **Run workflow**.
5. Abra a execução nova e aguarde.

Depois de mudar o endereço em `DJANGO_ALLOWED_HOSTS`, use uma execução nova por **Run workflow**, para carregar a configuração atual.

| Situação | Significado |
| --- | --- |
| `ci` amarelo | Verificações em andamento; espere |
| `ci` verde | Verificações aprovadas |
| Deploy com `Waiting for a runner` | Confira conexão e rótulos do passo 5 |
| `deploy` em execução | Aplicação sendo instalada; espere |
| `ci` e `deploy` verdes | Pipeline concluído com sucesso |
| Etapa vermelha | Abra a etapa e leia o erro; não considere o deploy aprovado |

## 9. Navegador: conferir a página

1. Volte à guia da porta 8000, aberta no passo 6.
2. Pressione **F5** uma vez para sair do erro antigo, caso ele ainda esteja na tela.
3. Confira que aparece **Versão em execução**, mensagem, commit e horário da última consulta.
4. Clique em **Ver resposta de saúde** para abrir o JSON em outra guia.

**Resultado esperado:** `status` igual a `ok` e `version` com o commit completo. Os primeiros 12 caracteres devem coincidir com o commit da página visual e com o da execução aprovada no GitHub.

## 10. Windows: preparar a alteração visual

A partir daqui, faça as alterações no computador. Deixe o runner Killercoda funcionando e a página remota aberta.

1. Abra o **VS Code → Arquivo → Abrir Pasta**.
2. Selecione `C:\Users\anton\Django-CI-CD-pipeline`.
3. Abra **Terminal → Novo Terminal** e escolha **PowerShell**.
4. Execute:

```powershell
cd C:\Users\anton\Django-CI-CD-pipeline
git status --short
```

Se aparecerem arquivos modificados que você já estava editando, preserve e termine esse trabalho antes de continuar. Não descarte as alterações.

Se a saída estiver vazia, execute:

```powershell
git switch main
git pull --ff-only origin main
git switch -c "demo/visual-$(Get-Date -Format yyyyMMddHHmmss)"
```

Se ainda não existir uma pasta `.venv` no projeto, execute:

```powershell
py -3.11 -m venv .venv
```

Se você tem Python 3.12 em vez do 3.11, use `py -3.12 -m venv .venv`.

Depois execute:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
$env:PATH = (Resolve-Path .venv\Scripts).Path + [IO.Path]::PathSeparator + $env:PATH
```

## 11. VS Code: apagar e substituir estes textos

Este exemplo parte da versão 3 transferida da origem e publica a versão 4. Se você já fez esta demonstração, use a versão 5 nos mesmos lugares.

### 11.1. Mensagem da aplicação

1. Abra **config → urls.py** no explorador do VS Code.
2. Localize esta linha:

```python
DEPLOY_MESSAGE = "Versão 3 — minha mudança chegou!"
```

3. Apague somente essa linha e cole no lugar:

```python
DEPLOY_MESSAGE = "Versão 4 — nova publicação confirmada!"
```

4. Salve com **Ctrl+S**.

### 11.2. Mensagens esperadas pelos testes

1. Abra **users → tests.py**.
2. Pressione **Ctrl+H**, para substituir texto nesse arquivo.
3. No campo **Localizar**, cole:

```text
Versão 3 — minha mudança chegou!
```

4. No campo **Substituir**, cole:

```text
Versão 4 — nova publicação confirmada!
```

5. Clique em **Substituir tudo**. São **duas ocorrências**: uma no teste de `/health/` e outra no teste da página.
6. Salve com **Ctrl+S**. Não altere os demais testes.

### 11.3. Cor e frase da página

1. Abra **users → templates → deployment.html**.
2. Pressione **Ctrl+F** e procure `#fff4d6`.
3. Na linha que começa com `.release {`, troque somente `#fff4d6` por `#eaf3ff`.
4. Na mesma linha, troque `#e7c46a` por `#b8d6fa`.
5. Procure a frase:

```text
Minha alteração passou pelo pipeline e apareceu nesta página.
```

6. Apague somente a frase, mantendo `<p ...>` e `</p>`, e coloque:

```text
A versão 4 foi publicada pelo pipeline neste repositório.
```

7. Salve com **Ctrl+S**. Não altere o JavaScript que aparece abaixo.

A versão nova terá cartão azul, mensagem nova e frase nova.

## 12. Windows: testar e enviar

No PowerShell do VS Code, dentro do projeto, execute:

```powershell
git add config/urls.py users/tests.py users/templates/deployment.html
.\.venv\Scripts\python.exe -m pre_commit run --all-files
```

**Deve aparecer:** Pylint com `Passed`.

Execute:

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe -m pytest -q
```

**Devem aparecer:** `no issues`, `No changes detected` e testes aprovados. A versão de referência tem **13 testes**. Se a mensagem esperada for diferente da recebida, confira as duas substituições do passo 11.2.

Um teste usa Bash. Se aparecer erro dizendo que não encontrou `bash`, prepare Bash no Windows, por exemplo com WSL, e confirme `bash --version` antes de repetir os testes.

Somente quando tudo passar, execute:

```powershell
git diff --cached
```

Confira que aparecem as alterações que você acabou de fazer. Se abrir uma visualização que ocupa o terminal, pressione **q** para sair. Depois execute:

```powershell
git commit -m "Demonstra atualizacao visual da versao 4"
git push -u origin HEAD
```

**Deve aparecer:** branch enviada e link para criar pull request. Se pedir login no Windows, conclua no navegador/Gerenciador de Credenciais do Git; não use a senha normal num prompt Git por HTTPS.

## 13. GitHub: publicar e observar a mudança

1. Deixe a guia da aplicação remota aberta na versão anterior.
2. Em outra guia, abra o repositório no GitHub.
3. Clique em **Compare & pull request** para a branch enviada. Se não aparecer, use **Pull requests → New pull request**, com `base: main` e `compare: demo/visual-...`, a branch criada no passo 10.
4. Em **Title**, escreva `Demonstracao visual da versao 4`.
5. Clique em **Create pull request**.
6. Aguarde as verificações do PR ficarem verdes. A aplicação ainda estará na versão anterior, pois PR não faz deploy.
7. Clique em **Merge pull request → Confirm merge**. Se aparecer **Squash and merge**, use essa opção e confirme.
8. Em **Actions**, abra a nova execução da `main` e aguarde `ci` e `deploy` verdes.
9. Observe a guia da aplicação, mantendo-a aberta e ativa. **Não pressione F5 nesta etapa.**

**Resultado esperado:** a página recarrega sozinha, mostra a versão 4, fica com o cartão azul e exibe **Atualização confirmada**, com os commits anterior e atual.

Executar o workflow no mesmo commit não altera mensagem ou cor. Para mudar a aparência, publique código novo conforme os passos 10 a 13.

## 14. Opcional: mostrar que um teste com falha impede a publicação

Este cenário usa um PR separado que deve ser fechado sem merge.

1. No PowerShell local, execute:

```powershell
git switch main
git pull --ff-only origin main
git switch -c "demo/falha-$(Get-Date -Format yyyyMMddHHmmss)"
```

2. Abra `users/tests.py`, localize `test_health_reports_version` e troque **somente a mensagem esperada nessa função** por `FALHA INTENCIONAL`. Não altere `config/urls.py`.
3. Salve. Rode `.\.venv\Scripts\python.exe -m pytest -q`: o teste deve falhar, pois a resposta real é diferente da mensagem esperada.
4. Para publicar esse cenário controlado, execute:

```powershell
git add users/tests.py
git commit -m "Demonstra bloqueio por teste com falha"
git push -u origin HEAD
```

5. Abra o PR como no passo 13. Observe `ci` vermelho e deploy ignorado; a aplicação continua com o commit publicado.
6. Clique em **Close pull request**, sem fazer merge.
7. Volte à branch principal local com `git switch main`.

## Se aparecer erro

| Erro ou situação | Correção |
| --- | --- |
| `Invalid username or token` | Refaça o passo 1; confira repositório, Contents Read-only e validade. Cole o token no campo Password |
| `Must not run with sudo` | Execute `sudo -iu github-runner` e `cd /home/github-runner/actions-runner`; configure como esse usuário |
| `config.sh: No such file or directory` | Confira `pwd`; use a pasta do passo 3 e baixe/extraia os arquivos do passo 4.2 |
| `already configured` | Não remova o registro. Inicie `./run.sh` no diretório do runner configurado |
| `session already exists` | Outra instância desse runner está ativa; mantenha apenas o serviço ou o terminal que já está rodando |
| Deploy esperando runner | Confira `Listening for Jobs`, online e rótulo `django-deploy`, conforme passo 5 |
| Erro 400 na página | Refaça o endereço no passo 7.1 e inicie execução nova pelo passo 8 |
| Página indisponível | Confira se a VM continua ativa e se o deploy terminou; cada VM tem outro endereço |
| Etapa vermelha no pipeline | Abra o job, clique na etapa vermelha e copie o erro, omitindo credenciais |

## Repetir em outro dia

Se a VM expirou, recomece do passo 2 com um token pessoal válido, ou crie outro no passo 1. A VM nova precisa do provisionamento, de runner novo e do endereço novo em `DJANGO_ALLOWED_HOSTS`. Abrir uma VM vazia e apertar Run workflow não prepara o ambiente.

Se a VM está ativa e o runner já mostra **Listening for Jobs**, não refaça o registro. Use os passos 8 e 9 para conferir o funcionamento ou 10 a 13 para demonstrar outra alteração.

## Opcional: testar a página somente no Windows

Depois de preparar a `.venv` no passo 10, execute no PowerShell:

```powershell
$env:DJANGO_SECRET_KEY = 'chave-apenas-para-teste-local'
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Abra `http://127.0.0.1:8000/` no navegador do Windows. O commit local aparece como `dev`. Para parar esse servidor local, pressione **Ctrl+C** no PowerShell. Mantenha o terminal do runner Killercoda funcionando. A confirmação do deploy remoto deve ser feita na URL da porta 8000 do Killercoda.
