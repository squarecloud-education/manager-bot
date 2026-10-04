import io, os, zipfile
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

# Carrega o .env antes dos módulos locais, que leem as variáveis ao serem importados
load_dotenv()

from squarecloud import AsyncSquareCloud, SquareCloudAPIError
import db
from views import AtivacaoMenu, SelectAplicacoes, ViewComAviso, avisar, mensagem_de_erro

ARQUIVOS_DEPENDENCIAS = {"python": "requirements.txt", "javascript": "package.json"}


class ManagerBot(commands.Bot):
    def __init__(self):
        # Só comandos de barra: as intents padrão bastam
        super().__init__(command_prefix=commands.when_mentioned, intents=discord.Intents.default())
        self.square = AsyncSquareCloud(os.getenv("SQUARE_KEY"))

    async def setup_hook(self):
        # Sincroniza uma vez por processo (o on_ready roda de novo a cada reconexão)
        await self.tree.sync()

    async def close(self):
        self.square.close()
        await super().close()


bot = ManagerBot()


@bot.event
async def on_ready():
    print(f"Bot pronto como {bot.user}!")


@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, erro: app_commands.AppCommandError):
    erro = getattr(erro, "original", erro)
    await avisar(interaction, mensagem_de_erro(erro))
    if not isinstance(erro, SquareCloudAPIError):
        raise erro


async def checar_ativacao(interaction: discord.Interaction) -> bool:
    if await db.verificar_ativacao(interaction.user):
        return True
    await interaction.response.send_message(
        "Você precisa ativar o bot na sua conta. Use o comando `/gerenciar_ativacao`", ephemeral=True
    )
    return False


@bot.tree.command(description="Envia um projeto .zip para a Square Cloud")
@app_commands.describe(
    upload_zip="O projeto compactado em .zip",
    nome="Nome da aplicação",
    memoria="Memória em MB (mínimo 256)",
    arquivo_principal="Arquivo que inicia o projeto, ex.: main.py ou index.js",
    descricao="Descrição da aplicação",
)
@app_commands.choices(
    linguagem=[
        app_commands.Choice(name="Python", value="python"),
        app_commands.Choice(name="JavaScript", value="javascript"),
    ]
)
async def deploy(
    interaction: discord.Interaction,
    upload_zip: discord.Attachment,
    nome: app_commands.Range[str, 1, 32],
    memoria: app_commands.Range[int, 256],
    linguagem: app_commands.Choice[str],
    arquivo_principal: str,
    descricao: app_commands.Range[str, 1, 280] | None = None,
):
    if not await checar_ativacao(interaction):
        return
    await interaction.response.defer(ephemeral=True, thinking=True)

    # O zip fica só na memória: nada de arquivo temporário para limpar depois
    dados = await upload_zip.read()
    try:
        with zipfile.ZipFile(io.BytesIO(dados)) as arquivo_zip:
            arquivos_no_zip = set(arquivo_zip.namelist())
    except zipfile.BadZipFile:
        await interaction.followup.send("O zip está incorreto ou inválido.")
        return

    if arquivo_principal not in arquivos_no_zip:
        await interaction.followup.send(f"O arquivo principal `{arquivo_principal}` não está no zip enviado.")
        return

    dependencias = ARQUIVOS_DEPENDENCIAS[linguagem.value]
    if dependencias not in arquivos_no_zip:
        await interaction.followup.send(f"O arquivo de dependências está ausente. Inclua o `{dependencias}` no projeto.")
        return

    if not arquivos_no_zip & {"squarecloud.app", "squarecloud.config"}:
        linhas = [
            f"MAIN={arquivo_principal}",
            f"MEMORY={memoria}",
            "VERSION=recommended",
            f"DISPLAY_NAME={nome}",
        ]
        if descricao:
            linhas.append(f"DESCRIPTION={descricao}")

        buffer = io.BytesIO(dados)
        with zipfile.ZipFile(buffer, "a") as arquivo_zip:
            arquivo_zip.writestr("squarecloud.app", "\n".join(linhas))
        dados = buffer.getvalue()

    app = await bot.square.apps.create(dados)
    await db.enviar_app(interaction.user, app["id"], app["name"])
    await interaction.followup.send(f"A aplicação **{app['name']}** foi enviada para a hospedagem com sucesso.")


@bot.tree.command(description="Lista e gerencia as suas aplicações")
async def apps(interaction: discord.Interaction):
    if not await checar_ativacao(interaction):
        return
    await interaction.response.defer(ephemeral=True, thinking=True)

    ids_do_usuario = {app["id"] for app in await db.obter_apps(interaction.user)}
    if not ids_do_usuario:
        await interaction.followup.send("Você não tem nenhuma aplicação hospedada.")
        return

    # Uma requisição traz todas as aplicações da conta, em vez de uma por app
    conta = await bot.square.account.me()
    aplicacoes = [app for app in conta["applications"] if app["id"] in ids_do_usuario]

    # Remove do banco as aplicações apagadas fora do bot
    apagadas = ids_do_usuario - {app["id"] for app in aplicacoes}
    if apagadas:
        await db.deletar_apps(interaction.user, apagadas)

    if not aplicacoes:
        await interaction.followup.send("Você não tem nenhuma aplicação hospedada.")
        return

    view = ViewComAviso()
    view.add_item(SelectAplicacoes(aplicacoes))
    await interaction.followup.send("Selecione uma aplicação para gerenciar:", view=view)


@bot.tree.command(description="Mostra se o bot está ativado na sua conta")
async def gerenciar_ativacao(interaction: discord.Interaction):
    ativo = await db.verificar_ativacao(interaction.user)
    await interaction.response.send_message(view=AtivacaoMenu(interaction.user, ativo), ephemeral=True)


bot.run(os.getenv("BOT_TOKEN"))
