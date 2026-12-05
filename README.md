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

