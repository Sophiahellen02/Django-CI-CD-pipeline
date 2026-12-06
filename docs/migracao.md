# Migração para o repositório da equipe

## Origem e destino

- Origem: `Andsonyz/Manutencao-de-Software-CI-CD`, snapshot `1d54d72` (inclui a demonstração visual da versão 3).
- Destino: `Sophiahellen02/Django-CI-CD-pipeline`, base `970609ce906f53e5008f67fcd25e29d1b69e2616`.
- Branch de revisão: `entrega/migracao-pipeline-completo`.
- A migração é entregue por PR para análise. Não autoriza nem executa merge ou deploy na `main` do destino.

## Comparação e mudanças

| Parte | Resultado |
| --- | --- |
| Aplicação Django/DRF | Configuração, modelos, serializers, endpoints e migrações preservados da origem |
| Página inicial | Transferidos template, CSS e JavaScript de detecção automática; mensagem da versão 3 preservada |
| `/health/` | Status, mensagem, commit e ausência de cache preservados |
| GitHub Actions | CI e CD transferidos sem retirar o Quality Gate; deploy só após aprovação na main |
| Link da aplicação para Actions | Adaptado para Sophiahellen02/Django-CI-CD-pipeline |
| SonarQube | Removida project key fixa da origem; organização e chave vêm da ação OIDC do projeto vinculado ao destino |
| Relatório | Movido de `relatorio/` para `docs/relatorio/`; PDF e Markdown preservados integralmente |
| Apresentação | Movida para `docs/apresentacao/`, com links relativos corrigidos e contexto histórico |
| Gerador PDF | Caminhos ajustados à nova organização |
| Banco SQLite | Removido do versionamento; `migrate` recria estrutura sem transportar usuários/dados pessoais |
| Configuração do editor | Retirada `.vscode/settings.json`, específica do ambiente de desenvolvimento |
| Skills e agentes | Não havia pastas desse tipo rastreadas em nenhuma das bases; incluídas exclusões para não entrarem na entrega |
| Tutorial | Guia completo adaptado ao destino e à versão 3 atual, com exemplo de publicação da versão 4 |

O histórico anterior do destino foi preservado. O PR não reescreve branches existentes. Ambientes virtuais, caches, banco local e credenciais da origem não foram copiados. Arquivos de dependência e configurações permanecem na raiz para preservar a execução e os workflows existentes.

## Validação

Antes da migração: **9 testes** aprovados na origem e **8 testes** aprovados na base do destino.

Após a transferência: **13 testes** aprovados no Windows, incluindo página/health, ausência de cache, API de perfis, persistência e rejeição de payload inválido, contrato de CI/CD, rejeição de SHA inválido, autenticação por token com banco novo, OpenAPI, Swagger e restrição de criação de perfis.

A validação Linux passou em contêiner descartável oficial `python:3.12-slim` (Python 3.12.16), com instalação limpa e banco SQLite novo: `pip check`, pre-commit/Pylint, Django check, verificação de migrações, `migrate`, 13 testes pytest, sintaxe dos scripts, Gunicorn real com consulta HTTP de SHA e validação OpenAPI. A cobertura pytest foi **93%**, incluindo os módulos de teste; não equivale à métrica SonarQube. O primeiro ensaio do contêiner exigiu marcar a cópia temporária como diretório Git seguro pela diferença de proprietário entre Windows e Linux; o ensaio corrigido passou integralmente.

Foram comparados 35 arquivos sem diferenças com o snapshot da origem, incluindo os artefatos de relatório. O PDF histórico foi preservado byte a byte. O JavaScript de atualização automática permaneceu idêntico; a diferença no template é o endereço do link para Actions. Os links Markdown locais foram conferidos após as movimentações.

O gerador foi executado numa pasta temporária após a movimentação e produziu PDF legível de três páginas. Uma revisão independente do diff não encontrou regressões concretas.

O [CI remoto do PR no destino](https://github.com/Sophiahellen02/Django-CI-CD-pipeline/actions/runs/47578320335) passou, incluindo Pylint, checks Django, pytest, Gunicorn, autenticação OIDC e Quality Gate SonarQube. O deploy ficou ignorado por ser PR. Essa execução comprova que o vínculo SonarQube do destino já funciona; não foi necessário alterá-lo.

## O que precisa ser configurado na conta do destino

O código pode ser testado sem credenciais de produção. Já o SonarQube e o deploy real dependem de configuração externa feita por administradores:

1. Conferir o vínculo SonarQube Cloud ao **destino**, Secretless analysis for GitHub Actions e análise pelo CI. O CI deste PR já confirmou essa integração funcionando. Numa instalação nova, a configuração não se transfere por Git.
2. Configurar o **Repository secret** `DJANGO_SECRET_KEY` e a variável `DJANGO_ALLOWED_HOSTS`. Não publicar os valores em arquivos.
3. Registrar runner Linux x64 no destino com `django-deploy`; preparar a VM pelo script de provisionamento.
4. Depois da revisão e aceite do PR, executar na `main`, abrir a porta 8000 e conferir o SHA publicado.

O acesso disponível para preparar este PR permite push, mas não administração do repositório. Não foram modificados secrets, permissões ou instalações de aplicativos no destino. Secrets e runner de deploy não foram auditados com esse acesso. Não é possível afirmar que um deploy remoto novo foi validado apenas porque o código passou nos testes. O gate Sonar permanece obrigatório.

## Evidências acadêmicas

As execuções citadas em `docs/relatorio/` e no roteiro são evidências reais **da origem**, mantidas com seus endereços originais. Não foram substituídas por links fictícios no destino. Após configurar e implantar o novo repositório, acrescentem suas novas evidências à entrega.
