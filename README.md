<p align="center">
  <a href="https://squarecloud.app/pt-br/bots/discord"><img alt="Bot que hospeda aplicações para Discord: Com a API da Square Cloud, sem sair do Discord" src="https://cdn.squarecloud.app/png/github/cover/manager-bot.png" width="100%"></a>
</p>

# Bot para Discord que hospeda aplicações com a API da Square Cloud

> **In English:** a Discord bot in Python that lets your users deploy and control applications through the Square Cloud API, with activation paid through Mercado Pago. The README is in Portuguese because the project comes from a YouTube course in Portuguese.

Bot gerenciador feito com discord.py e o [SDK Python da Square Cloud](https://github.com/squarecloudofc/sdk-api-py): os usuários ativam o bot com um pagamento pelo Mercado Pago, enviam projetos `.zip` com `/deploy` e iniciam, param, reiniciam ou deletam as suas aplicações com `/apps`, sem sair do Discord. O código foi escrito em uma série de aulas do canal da **Square Cloud**.

**[Assista à playlist](https://www.youtube.com/playlist?list=PLHWgkdFp1yhgViA0CjVsYEqkVPbFSigW7)** · [Hospede o bot](#como-hospedar-na-square-cloud) · [Documentação do SDK](https://docs.squarecloud.app/pt-br/sdks/py/client)

<table>
<tr>
<td width="33%" valign="top"><picture><source media="(prefers-color-scheme: dark)" srcset="https://cdn.squarecloud.app/png/github/tile/cloud-dark.png"><img alt="Uma nuvem que recebe um envio" src="https://cdn.squarecloud.app/png/github/tile/cloud-light.png" width="100%"></picture><br><b>Deploy pelo Discord</b><br>O usuário envia um .zip com /deploy.</td>
<td width="33%" valign="top"><picture><source media="(prefers-color-scheme: dark)" srcset="https://cdn.squarecloud.app/png/github/tile/controls-dark.png"><img alt="Três aplicações com botões" src="https://cdn.squarecloud.app/png/github/tile/controls-light.png" width="100%"></picture><br><b>Controle com botões</b><br>Iniciar, parar, reiniciar e deletar em /apps.</td>
<td width="33%" valign="top"><picture><source media="(prefers-color-scheme: dark)" srcset="https://cdn.squarecloud.app/png/github/tile/pix-dark.png"><img alt="Um QR Code e a confirmação" src="https://cdn.squarecloud.app/png/github/tile/pix-light.png" width="100%"></picture><br><b>Ativação paga</b><br>O pagamento passa pelo Mercado Pago.</td>
</tr>
</table>

| Do que você precisa | |
| --- | --- |
| Memória | 256 MB de RAM para o bot, mais a das aplicações dos seus usuários |
| Plano | [Standard](https://squarecloud.app/pt-br/pricing) ou superior, por causa do banco de dados |
| Linguagem | Python 3.11 ou mais recente, com discord.py 2.7 |
| Banco de dados | MongoDB |
| Pagamento | Uma conta do Mercado Pago |

> [!NOTE]
> O código foi atualizado para o [SDK Python da Square Cloud v5](https://pypi.org/project/squarecloud-api/) (`squarecloud-api~=5.1`), então ele é um pouco diferente do mostrado nos vídeos, que usavam a v4.

## Comandos

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="https://cdn.squarecloud.app/png/github/band/gerencia-dark.png"><img alt="Do Discord para a API e da API para as aplicações" src="https://cdn.squarecloud.app/png/github/band/gerencia-light.png" width="100%"></picture></p>

| Comando | O que faz |
| --- | --- |
| `/gerenciar_ativacao` | Mostra se o bot está ativado na sua conta e gera o pagamento da ativação |
| `/deploy` | Envia um projeto Python ou JavaScript em `.zip` para a Square Cloud |
| `/apps` | Lista as suas aplicações, com botões para iniciar, parar, reiniciar e deletar |

O valor da ativação é a constante `PRECO_ATIVACAO`, em `pagamentos.py`.

## Como hospedar na Square Cloud

### 1. Crie sua conta e escolha um plano

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="https://cdn.squarecloud.app/png/github/band/account-dark.png"><img alt="A sua conta, o plano e o pagamento" src="https://cdn.squarecloud.app/png/github/band/account-light.png" width="100%"></picture></p>

1. Cadastre-se na [página de cadastro da Square Cloud](https://squarecloud.app/pt-br/signup) com o seu e-mail.
2. Escolha um plano. A hospedagem precisa de um plano ativo, e o banco de dados e o envio do projeto pedem um. O bot usa só 256 MB de RAM, mas guarda os dados em um **MongoDB**, e bancos de dados na Square Cloud exigem o **plano Standard** ou superior. O Standard também tem RAM para as aplicações que os seus usuários vão enviar. Compare todos na [página de planos](https://squarecloud.app/pt-br/pricing).

> [!IMPORTANT]
> As aplicações enviadas com `/deploy` ficam na conta dona da `SQUARE_KEY` e usam a RAM do **seu** plano.

### 2. Crie o banco MongoDB

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="https://cdn.squarecloud.app/png/github/band/mongo-dark.png"><img alt="O banco MongoDB é criado e entrega a URL de conexão" src="https://cdn.squarecloud.app/png/github/band/mongo-light.png" width="100%"></picture></p>

1. Crie um banco **MongoDB** no [dashboard da Square Cloud](https://squarecloud.app/pt-br/dashboard) (veja [como criar um banco de dados](https://docs.squarecloud.app/pt-br/tutorials/how-to-deploy-your-database)).
2. Na página do banco, copie a URL de conexão e baixe o certificado. Salve o certificado com o nome `certificate.pem`: ele vai junto do projeto no passo 5.

### 3. Crie o bot no Discord

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="https://cdn.squarecloud.app/png/github/band/bot-dark.png"><img alt="O bot no Discord, o token e o convite" src="https://cdn.squarecloud.app/png/github/band/bot-light.png" width="100%"></picture></p>

1. No [Discord Developer Portal](https://discord.com/developers/applications), clique em **New Application** e dê um nome ao bot.
2. Na aba **Bot**, clique em **Reset Token** e copie o token. Guarde-o em segredo: ele controla o seu bot.
3. Convide o bot para o seu servidor: em **OAuth2 > URL Generator**, marque `bot` e `applications.commands` e abra o link gerado. Este bot usa só comandos de barra, então não precisa de intents privilegiadas.

### 4. Pegue as chaves da Square Cloud e do Mercado Pago

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="https://cdn.squarecloud.app/png/github/band/chaves-dark.png"><img alt="As chaves da Square Cloud e do Mercado Pago" src="https://cdn.squarecloud.app/png/github/band/chaves-light.png" width="100%"></picture></p>

- **Square Cloud:** crie uma chave de API nas [configurações de segurança da sua conta](https://squarecloud.app/pt-br/account/security). Ela aparece uma única vez: copie na hora.
- **Mercado Pago:** no [painel de desenvolvedores](https://www.mercadopago.com.br/developers/panel/app), crie uma aplicação e copie o **Access Token** das credenciais de produção.

### 5. Prepare o projeto

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="https://cdn.squarecloud.app/png/github/band/download-dark.png"><img alt="Do repositório para um arquivo zip" src="https://cdn.squarecloud.app/png/github/band/download-light.png" width="100%"></picture></p>

1. No topo desta página, clique em **Code > Download ZIP** e extraia o arquivo.
2. Coloque o `certificate.pem` (passo 2) dentro da pasta extraída.
3. Selecione **todos os arquivos dentro da pasta** e compacte-os em um novo `.zip`. Compacte os arquivos, não a pasta: o `squarecloud.app` precisa ficar na raiz do zip.

### 6. Envie para a Square Cloud

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="https://cdn.squarecloud.app/png/github/band/upload-dark.png"><img alt="O zip sobe e a aplicação fica online" src="https://cdn.squarecloud.app/png/github/band/upload-light.png" width="100%"></picture></p>

1. Abra a [página de nova aplicação](https://squarecloud.app/pt-br/dashboard/new) e solte nela o `.zip` que você criou.
2. Em **Variáveis de ambiente**, adicione:

   | Variável | Valor |
   | --- | --- |
   | `BOT_TOKEN` | O token do bot (passo 3) |
   | `SQUARE_KEY` | A chave de API da Square Cloud (passo 4) |
   | `DATABASE_URL` | A URL de conexão do MongoDB (passo 2) |
   | `MP_TOKEN` | O Access Token do Mercado Pago (passo 4) |

3. Clique em **Realizar o deploy**.

### 7. Teste o bot

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="https://cdn.squarecloud.app/png/github/band/test-dark.png"><img alt="O bot responde no Discord e os logs mostram" src="https://cdn.squarecloud.app/png/github/band/test-light.png" width="100%"></picture></p>

Use `/gerenciar_ativacao` para ativar a sua conta, depois `/deploy` para enviar um projeto e `/apps` para gerenciá-lo. Se o bot não responder, abra a aplicação no [dashboard da Square Cloud](https://squarecloud.app/pt-br/dashboard) e confira os logs. O [guia de bots do Discord](https://docs.squarecloud.app/pt-br/tutorials/bots/discord) tem mais detalhes, e [esta página](https://docs.squarecloud.app/pt-br/platform/troubleshooting/discord-bot-errors) explica os erros mais comuns.

## Rodando no seu computador

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="https://cdn.squarecloud.app/png/github/band/local-dark.png"><img alt="O terminal, as variáveis e o bot no Discord" src="https://cdn.squarecloud.app/png/github/band/local-light.png" width="100%"></picture></p>

1. Instale as dependências: `pip install -r requirements.txt`
2. Crie um arquivo `.env` com as variáveis do passo 6 e coloque o `certificate.pem` ao lado do `main.py`. Nunca publique essas chaves.
3. Rode o bot: `python main.py`
4. Para conferir a regra de pagamento (só pagamentos aprovados ativam o bot), rode `python test_pagamentos.py`.

## Ajuda e contribuição

- Dúvidas sobre hospedagem: [suporte da Square Cloud](https://squarecloud.app/pt-br/support) ou a [comunidade no Discord](https://discord.gg/squarecloudofc).
- Um problema neste projeto: abra uma issue ou um pull request neste repositório.
- Uma falha de segurança: avise em particular, como explica a [política de divulgação de vulnerabilidades](https://squarecloud.app/pt-br/legal/disclosure).

Mais projetos prontos para hospedar: [Square Cloud Education](https://github.com/squarecloud-education).

<p align="center">
  <a href="https://squarecloud.app/pt-br/signup"><img alt="Square Cloud: hospedagem em nuvem all-in-one. Aplicações, bancos de dados, armazenamento, rede e IA em um só lugar" src="https://cdn.squarecloud.app/png/github/cover/footer-pt.png" width="100%"></a>
</p>
