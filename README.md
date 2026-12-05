# Portal Voz do Aluno

Projeto do 1º ano de Desenvolvimento de Sistemas do CETI Profª Júlia Nunes Alves, em Teresina, PI. O aluno envia uma sugestão ou reclamação, recebe um protocolo e acompanha o retorno. O Grêmio atende os casos em uma fila restrita.

## Sobre o projeto

O **Voz do Aluno** é um site em que os estudantes da escola mandam sugestões e reclamações para o Grêmio Estudantil, de forma organizada e segura.

**Como funciona:**

1. O aluno entra com o e-mail institucional e escreve a mensagem. Ele escolhe se quer se identificar ou ficar anônimo.
2. O sistema gera um **número de protocolo**, como em um atendimento.
3. O Grêmio vê as mensagens em uma fila restrita, muda a situação (Recebido, Em análise, Concluído) e responde.
4. O aluno acompanha o andamento e lê a resposta pelo protocolo.

**Tecnologias:** Python, Django, HTML, CSS, JavaScript e SQLite.

### Telas

| Entrada no portal | Envio da mensagem |
| --- | --- |
| ![Tela de entrada](docs/capturas/1-entrar.png) | ![Formulário de envio](docs/capturas/2-enviar.png) |

| Fila do Grêmio | Protocolo com a resposta |
| --- | --- |
| ![Fila do Grêmio](docs/capturas/3-fila-gremio.png) | ![Protocolo do aluno](docs/capturas/4-protocolo-aluno.png) |

*Capturas feitas no ambiente de desenvolvimento, com contas e mensagens fictícias.*

### Minha participação

- **Ideia e documentação:** planejamento do projeto, descrição do funcionamento e apresentação.
- **Testes e revisão:** teste do fluxo completo (envio, protocolo e resposta do Grêmio), revisão do código e busca de erros.

---

*A partir daqui, o guia técnico original do projeto.*

## 1. O que instalar e onde mexer

| Programa | Para que serve |
| --- | --- |
| [Python 3.12 ou 3.13](https://www.python.org/downloads/) | Executa o back-end e instala o Django com pip. |
| [Visual Studio Code](https://code.visualstudio.com/) | Edita o código. A extensão Python ajuda a ler e executar os arquivos. |
| PowerShell e um navegador | O PowerShell roda os comandos. Chrome, Edge ou Firefox abre o portal. |
| [Git](https://git-scm.com/) e conta no [GitHub](https://github.com/) | Permitem que as duplas trabalhem em alterações separadas e peçam revisão. São necessários para colaborar no repositório. |

| Pasta ou arquivo | Linguagem e função |
| --- | --- |
| `frontend/templates/` | HTML com campos que o Django preenche. `base.html` reúne o cabeçalho e o menu. `inicio.html` tem o formulário de envio. |
| `frontend/static/` | CSS para visual e responsividade, JavaScript para mostrar o campo de nome e imagens da escola. |
| `backend/casos/` | Python com Django. `models.py` define as tabelas, `forms.py` valida campos, `views.py` controla as páginas e `acesso.py` verifica permissões. |
| `backend/core/` | Configuração do servidor, endereços das páginas e conexão com o banco. |

O Django já cria e consulta as tabelas. No computador, ele usa SQLite, que vem com o Python. Para publicar o portal, a configuração usa PostgreSQL. Para começar, basta editar HTML, CSS e Python. JavaScript entra nas pequenas interações da tela. O projeto roda com o servidor Django e o navegador.

## 2. Abrir o projeto no Windows

Descompactem o ZIP. No VS Code, usem **Arquivo → Abrir Pasta** e escolham a pasta `portal-voz-do-aluno`, a que contém `backend` e `frontend`. Abram **Terminal → Novo Terminal** e executem uma linha por vez.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\.venv\Scripts\python.exe backend\manage.py migrate
.\.venv\Scripts\python.exe backend\manage.py runserver 127.0.0.1:8000
```

Com o terminal aberto, acessem [http://127.0.0.1:8000](http://127.0.0.1:8000). O mesmo comando serve para abrir o portal no computador de cada desenvolvedor. Ele começa com a tela de entrada e um banco vazio. Para parar, usem **Ctrl+C**. Se tiverem Python 3.13, usem `py -3.13` na primeira linha. Se o comando `py` estiver indisponível, confiram `python --version` e usem `python -m venv .venv`. No Linux e no macOS, usem `python3 -m venv .venv` e `.venv/bin/python` nas demais linhas.

Para criar e-mails fictícios para o trabalho dos desenvolvedores, façam um CSV no formato `email,turma,perfil` com endereços de teste do domínio exigido. Usem `contas importar` e `contas convidar-turma` no modo padrão. Nesse modo, o convite aparece no terminal e o banco local fica separado do usado pela professora.

## 3. Primeiro teste com os dois estudantes

A professora deve fazer esta etapa no computador autorizado pela escola. O arquivo **Lista_Privada_Piloto_Voz_do_Aluno.csv**, entregue à parte, já contém os dois e-mails e os perfis solicitados. Usei **1º ano de Desenvolvimento de Sistemas** como turma inicial dos dois. Confiram o nome oficial e a turma de cada estudante antes de importar. Guardem esse arquivo para a professora. Ele fica fora da pasta compartilhada da equipe e do GitHub.

### A. Preparar o banco do piloto

Depois de instalar as dependências como na seção 2, pare o servidor de desenvolvimento com **Ctrl+C**. Crie a pasta `dados-privados` dentro do seu projeto local e mova o CSV para ela. Execute no PowerShell da professora:

```powershell
$env:VOZ_MODO = 'piloto-local'
.\.venv\Scripts\python.exe backend\manage.py migrate
.\.venv\Scripts\python.exe backend\manage.py contas importar dados-privados\Lista_Privada_Piloto_Voz_do_Aluno.csv
```

O terminal deve informar **2 contas incluídas** na primeira importação. Elas ficam pendentes até que os estudantes criem as próprias senhas. A coluna `perfil` marca o papel no primeiro cadastro, com valores `aluno` ou `gremio`. Em um cadastro já existente, usem os comandos da tabela abaixo para mudar a permissão ou a turma.

### B. Enviar os convites por e-mail

Peça à TI ou à rede os dados de um remetente SMTP institucional autorizado. SMTP é o serviço que o portal usa para entregar as mensagens. A configuração pertence à professora ou ao técnico autorizado. Use os valores fornecidos pela TI no mesmo terminal. Os valores abaixo são exemplos.

```powershell
$env:VOZ_SMTP_HOST = 'smtp.exemplo.edu.br'
$env:VOZ_SMTP_PORTA = '587'
$env:VOZ_SMTP_USUARIO = 'portal@exemplo.edu.br'
$env:VOZ_REMETENTE = 'portal@exemplo.edu.br'
$vozCredencial = Get-Credential -UserName $env:VOZ_SMTP_USUARIO -Message 'Credencial SMTP do portal'
$env:VOZ_SMTP_SENHA = $vozCredencial.GetNetworkCredential().Password
try {
    .\.venv\Scripts\python.exe backend\manage.py contas convidar-turma '1º ano de Desenvolvimento de Sistemas'
} finally {
    Remove-Item Env:VOZ_SMTP_SENHA -ErrorAction SilentlyContinue
    Remove-Variable vozCredencial -ErrorAction SilentlyContinue
}
```

Se os estudantes forem de turmas diferentes, execute o comando de convite uma vez para cada turma, dentro do bloco `try`. Se o envio indicar falha, confira a autenticação e a porta com a TI. Uma conexão aceita pelo serviço de e-mail ainda pode cair no filtro de spam da caixa escolar, então confirme com cada estudante se o convite chegou. Sem o SMTP institucional configurado, o teste de entrega fica pendente. A professora pode abrir o código e a tela do portal enquanto aguarda essa configuração.

### C. Confirmar o acesso dos dois perfis

No mesmo terminal do piloto, depois do envio, inicie o portal:

```powershell
.\.venv\Scripts\python.exe backend\manage.py runserver 127.0.0.1:8000 --insecure
```

O endereço funciona **somente no computador da professora**. Cada estudante abre seu convite e cadastra sua própria senha ali, em uma janela separada, usando seu e-mail e código. O parâmetro `--insecure` habilita os arquivos CSS, JS e imagens no servidor local com a depuração desligada. Mantenha o endereço `127.0.0.1` e a sessão supervisionada. Para que cada estudante use o próprio computador, é preciso publicar o portal institucional com HTTPS, conforme a seção de hospedagem.

1. O perfil **Aluno** envia uma sugestão de teste e abre **Meus protocolos**. Confiram que o nome vem oculto, a turma está preenchida e a fila do Grêmio fica restrita.
2. O perfil **Grêmio** entra em outra sessão, abre **Fila do Grêmio** e responde à sugestão de teste.
3. O perfil **Aluno** atualiza seu protocolo e confirma que recebeu a resposta. Cada estudante encerra a sessão ao terminar.

O modo de piloto tem seu próprio arquivo SQLite e sua própria chave. Os desenvolvedores trabalham com o modo padrão e exemplos fictícios. Para voltar ao ambiente normal no mesmo terminal, pare o servidor e execute `Remove-Item Env:VOZ_MODO`.

### Operações da escola

A professora mantém a lista e o acesso ao piloto. Na versão atual, o cadastro e as alterações de perfil passam pelo terminal. A equipe pode propor um painel do professor como próxima etapa, após validar os dois perfis.

Cada linha do CSV cria uma conta pendente associada à sua turma. Uma nova importação inclui novas contas e preserva as existentes. Para adicionar outras turmas, repitam a importação e convidem uma turma por vez. Nos modos piloto-local e produção, o comando de convite envia uma mensagem individual por SMTP, com código válido por 48 horas. Testem a entrega primeiro com uma caixa de e-mail de teste autorizada pela escola.

Nos exemplos abaixo, o endereço é fictício. As funções administrativas devem ser executadas por um responsável autorizado com acesso ao ambiente.

| Operação | Argumentos após `python backend/manage.py` |
| --- | --- |
| Autorizar aluno como membro do Grêmio | `contas gremio ensaio.voz.01@aluno.edu.pi.gov.br` |
| Remover acesso ao Grêmio | `contas retirar-gremio ensaio.voz.01@aluno.edu.pi.gov.br` |
| Reenviar convite ou permitir troca de senha após verificar o pedido | `contas convidar ensaio.voz.01@aluno.edu.pi.gov.br` |
| Bloquear conta, invalidar senha e convite e retirar o papel de Grêmio | `contas bloquear ensaio.voz.01@aluno.edu.pi.gov.br` |
| Liberar conta bloqueada e depois emitir novo convite | `contas desbloquear ensaio.voz.01@aluno.edu.pi.gov.br` e depois `contas convidar ...` |
| Corrigir a turma para uma turma já cadastrada | `contas trocar-turma ensaio.voz.01@aluno.edu.pi.gov.br "Nome da turma"` |
| Remover contadores de acesso com mais de um dia | `contas limpar-tentativas` |

No Windows, usem `.\.venv\Scripts\python.exe` no lugar de `python` se o ambiente virtual não estiver ativo. Em lotes, repetir `convidar-turma` deixa os convites válidos em uso. Para substituí-los entre as contas pendentes, acrescentem `--reenviar`. O comando individual também serve para recuperação de senha. Depois que a senha muda, as sessões antigas perdem a validade.

## 4. Dividir entre os quatro alunos

| Pessoa | Pasta principal | Primeira tarefa |
| --- | --- | --- |
| Front-end 1 | `frontend/templates`, `frontend/static` | Revisar entrada, cadastro e formulário no celular. Conferir rótulos, campos obrigatórios e navegação pelo teclado. |
| Front-end 2 | `frontend/templates`, `frontend/static` | Revisar lista de protocolos e fila do Grêmio. Conferir telas vazias, filtros, datas e legibilidade dos retornos. |
| Back-end 1 | `backend/casos/forms.py`, `backend/casos/acesso.py`, `backend/casos/management` | Ensaiar importação, convite, entrada, bloqueio e troca de turma com dados fictícios. |
| Back-end 2 | `backend/casos/models.py`, `backend/casos/views.py`, `backend/casos/tests.py` | Revisar acesso aos casos e histórico. Ensaiar a passagem de SQLite para PostgreSQL com dados fictícios. |

Mesmo separados em pastas, os dois lados formam um único site. O Django entrega o HTML e valida as ações no servidor. **Combinem os nomes dos campos antes de mexer no formulário** e mantenham `{% csrf_token %}` nas páginas que enviam dados. Para criar ou alterar uma tabela, quem mexer no modelo roda `makemigrations` e `migrate` e envia o arquivo de migração ao repositório. Para verificar o conjunto, rodem `python backend/manage.py test casos`. Uma revisão rápida de alguém da outra dupla antes de juntar cada alteração ajuda a evitar quebra no fluxo.

Para a primeira reunião, abram o repositório no VS Code e percorram juntos os arquivos `frontend/templates/inicio.html`, `backend/casos/views.py` e `backend/casos/models.py`. Deem uma tarefa pequena a cada pessoa da tabela. No GitHub, cada dupla deve trabalhar em uma branch, enviar suas alterações em um pull request e pedir revisão antes de juntar na branch principal. A escola ou o professor responsável mantém a propriedade do repositório e autoriza a publicação.

## 5. Ampliar o piloto para a primeira turma

1. **Primeiro, ensaiem com dados fictícios.** Mostrem os dois perfis, o convite, a rejeição de e-mail da rede fora da lista, a rejeição de código usado, a turma preenchida e um retorno do Grêmio. Copiem o endereço do protocolo e tentem abri-lo com outra conta comum. O caso deve ficar indisponível.
2. **Antes de importar e-mails verdadeiros, alinhem o piloto com a direção e o responsável pela proteção de dados da rede.** Registrem quem é o controlador, a finalidade, a base legal aplicável, o período do piloto, quem acessa os dados, o prazo para eliminar cada tipo de registro e o canal para o exercício de direitos. Avaliem o melhor interesse dos estudantes. Atualizem a página `frontend/templates/privacidade.html` para refletir as decisões, inclusive o prazo, as regras de encaminhamento, as operações de hospedagem e o contato da rede. O aviso atual é um rascunho. [LGPD, especialmente arts. 6º, 14, 18 e 46](https://planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709compilado.htm) · [Enunciado da ANPD sobre dados de crianças e adolescentes](https://bibliotecadigital.mj.gov.br/handle/1/10215?locale=pt_BR).
3. **Definam a supervisão do Grêmio.** Usem contas individuais, limitem o acesso a quem atende o piloto e removam a permissão ao sair da função. A direção precisa definir como tratar relatos sensíveis e possíveis ofensas. Qualquer consulta excepcional ao vínculo de autoria deve ficar sob responsabilidade de pessoal designado, com justificativa e registro. Sigilo, limites do acesso e medidas do regimento precisam ser explicados aos alunos. O Grêmio vê a turma, o texto e, quando escolhido, o nome. Turmas pequenas e detalhes do texto podem permitir deduções sobre quem escreveu.
4. **Subam um ambiente separado e ensaiem a operação.** Confirmem HTTPS, envio e recebimento de e-mail, backups com restauração de teste, revogação de acesso, limitação de tentativas e prazo de descarte. Guardem lista e banco apenas em ambientes institucionais aprovados e restrinjam o acesso a operador designado. A equipe de desenvolvimento pode usar exemplos fictícios. O arquivo `.gitignore` ajuda a manter bancos, CSVs e chaves fora do Git. Confiram os arquivos antes de cada envio.
5. **Abram só para a turma piloto.** Enviem os convites de um primeiro grupo pequeno. Observem entrega, dúvidas no login, prazo de resposta e necessidade de orientação. Revisem com a direção e o Grêmio antes de convidar outras turmas. Se o ambiente real ainda estiver em preparação no dia da feira, apresentem a demonstração local.

O vínculo entre conta e protocolo fica separado da tabela do caso. Isso oculta a identidade na interface do Grêmio e permite que o aluno leia a resposta. Esse registro ainda é dado pessoal. A senha fica protegida por hash do Django. A decisão disciplinar cabe à escola, conforme o regimento. O portal permite publicar andamento, que o aluno acompanha pelo site. O projeto não tem integração oficial de login da rede, painel público de reclamações, disparo de retorno por e-mail nem operação automatizada de exclusão e auditoria do banco. Se a rede oferecer login institucional integrável, ele pode substituir a senha própria em uma etapa futura. A lista da escola ainda terá de controlar quem pode entrar.

## 6. GitHub e hospedagem

**Para a feira**, usem o notebook da equipe e o endereço local. O GitHub pode armazenar o código e receber as alterações das duas duplas. O GitHub Pages hospeda páginas estáticas, e a própria documentação alerta contra o uso em transações sensíveis, como enviar senhas. Ele pode servir a uma página pública de apresentação com capturas fictícias. [Limites do GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits).

**Para o piloto real**, priorizem hospedagem autorizada pela escola ou pela rede, com HTTPS, Python, PostgreSQL persistente, backup, segredos do servidor e serviço institucional de e-mail. Se precisarem de fornecedor, por exemplo Render com serviço web e banco persistente, a rede deve aprovar a contratação, as condições de tratamento e a região do armazenamento antes do piloto. No Render gratuito, o banco gratuito vence após 30 dias e o serviço gratuito pode hibernar. Reservem esse plano a testes com dados fictícios, caso alguém da equipe prepare um ambiente de ensaio. [Limites do Render gratuito](https://render.com/docs/free).

### Colocar em servidor com ajuda do responsável técnico

A partir da raiz do repositório, instalem `backend/requirements-producao.txt`. Definam os segredos no painel do provedor ou no gerenciador institucional. Copiem apenas os nomes abaixo para instruções internas, mantendo os valores reais fora do código.

| Configuração | Valor esperado |
| --- | --- |
| `VOZ_MODO` | `producao` |
| `VOZ_HOST` | Host autorizado, como `portal.exemplo.edu.br`, sem `https://` |
| `VOZ_CHAVE` | Chave aleatória com pelo menos 50 caracteres. Gere em terminal privado com `python -c "import secrets; print(secrets.token_urlsafe(64))"`. |
| `VOZ_DB_HOST`, `VOZ_DB_NOME`, `VOZ_DB_USUARIO`, `VOZ_DB_SENHA` | Informações do PostgreSQL. Configure a CA confiável para o padrão `verify-full`. |
| `VOZ_DB_PORTA`, `VOZ_DB_SSLMODE` | Opcionais. Padrões `5432` e `verify-full`. Validem o certificado e o nome do servidor conforme o provedor. |
| `VOZ_SMTP_HOST`, `VOZ_SMTP_USUARIO`, `VOZ_SMTP_SENHA`, `VOZ_SMTP_PORTA`, `VOZ_REMETENTE` | Dados do serviço de e-mail aprovado. O padrão para a porta é `587` com STARTTLS. A porta `465` usa TLS desde a conexão. |
| `VOZ_CONTATO` | Canal institucional para privacidade. |
| `VOZ_PROXY_HTTPS` | Use `1` somente se o proxy confiável remover cabeçalhos do cliente, definir `X-Forwarded-Proto` e for o único caminho de entrada. Em outros cenários, configure HTTPS conforme o servidor. |

No servidor Linux, com o ambiente virtual ativo e as variáveis acima configuradas:

```bash
python -m pip install -r backend/requirements-producao.txt
python backend/manage.py check --deploy
python backend/manage.py migrate --noinput
python backend/manage.py collectstatic --noinput
gunicorn --chdir backend --bind "0.0.0.0:${PORT:-8000}" core.wsgi:application
```

O diagnóstico de implantação pode sugerir HSTS para subdomínios e inclusão na lista de preload. Essas opções dependem da política do domínio administrado pela rede. Façam as migrações em uma etapa controlada antes do início do serviço e rodem o Gunicorn atrás do proxy HTTPS configurado pelo responsável técnico. Configurem também limitação por IP ou na borda para `/entrar/` e `/primeiro-acesso/`. A aplicação limita tentativas por conta no banco. Habilitem alertas de falhas, a limpeza periódica dos contadores e das sessões (`python backend/manage.py clearsessions`) e a rotina de retenção definida pela escola. Validem tudo com uma caixa de e-mail e contas de teste autorizadas, em especial o envio SMTP pelo provedor. A configuração do servidor deve passar pela [lista de implantação do Django](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/).

## O que mudou em relação ao HTML da turma

O brasão, o megafone e a paleta azul e amarela vieram do protótipo. A nova versão mantém sugestões e reclamações em um banco sob controle do Django. A consulta do próprio protocolo e a fila restrita substituem a exposição de relatos em mural. A versão inicial não migra registros de armazenamento local ou Firebase. Qualquer reaproveitamento de registros antigos deve ser decidido pela escola.
