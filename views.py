import discord
from discord import ui
from squarecloud import SquareCloudAPIError
from squarecloud.types import AppSummary, RuntimeStats
import db
from pagamentos import gerar_pagamento, pagamento_aprovado


def mensagem_de_erro(erro: Exception) -> str:
    if isinstance(erro, SquareCloudAPIError):
        return f"A Square Cloud recusou a operação: `{erro.code}`"
    return "Ocorreu um erro inesperado. Tente novamente."


async def avisar(interaction: discord.Interaction, mensagem: str):
    if interaction.response.is_done():
        await interaction.followup.send(mensagem, ephemeral=True)
    else:
        await interaction.response.send_message(mensagem, ephemeral=True)


class AvisaErros:
    # Mostra o erro para o usuário em vez de deixar a interação falhar em silêncio
    async def on_error(self, interaction: discord.Interaction, erro: Exception, item: ui.Item):
        await avisar(interaction, mensagem_de_erro(erro))
        if not isinstance(erro, SquareCloudAPIError):
            await super().on_error(interaction, erro, item)


class ViewComAviso(AvisaErros, ui.View):
    pass


class EmbedAplicacao(discord.Embed):
    def __init__(self, app: AppSummary, status: RuntimeStats):
        descricao = [f"```{app['desc']}```"] if app.get("desc") else []
        descricao.append("🟢`Online`" if status["running"] else "🔴`Offline`")
        super().__init__(title=app["name"], description="\n".join(descricao))
        self.add_field(name="CPU", value=status["cpu"])
        self.add_field(name="RAM", value=status["ram"])
        self.add_field(name="Armazenamento", value=status["storage"])
        self.add_field(name="Rede Total", value=status["network"]["total"])


class SelectAplicacoes(ui.Select):
    def __init__(self, aplicacoes: list[AppSummary]):
        # O Discord aceita no máximo 25 opções por menu
        self.aplicacoes = {app["id"]: app for app in aplicacoes[:25]}
        opcoes = [discord.SelectOption(label=app["name"], value=app_id) for app_id, app in self.aplicacoes.items()]
        super().__init__(placeholder="Selecione uma aplicação", options=opcoes)

    async def callback(self, interaction: discord.Interaction):
        app = self.aplicacoes[self.values[0]]
        await interaction.response.defer(ephemeral=True, thinking=True)
        status = await interaction.client.square.apps.status(app["id"])
        # Efêmero: só o dono da aplicação vê (e pode clicar) os botões
        await interaction.followup.send(embed=EmbedAplicacao(app, status), view=MenuAplicacao(app, status), ephemeral=True)


class MenuAplicacao(ViewComAviso):
    def __init__(self, app: AppSummary, status: RuntimeStats):
        super().__init__(timeout=600)
        self.aplicacao = app
        rodando = status["running"]
        self.iniciar.disabled = rodando
        self.parar.disabled = not rodando
        self.reiniciar.disabled = not rodando

    @ui.button(label="Iniciar", style=discord.ButtonStyle.green)
    async def iniciar(self, interaction: discord.Interaction, botao: ui.Button):
        await self.executar_acao(interaction, botao, "Iniciando...", interaction.client.square.apps.start)

    @ui.button(label="Parar", style=discord.ButtonStyle.red)
    async def parar(self, interaction: discord.Interaction, botao: ui.Button):
        await self.executar_acao(interaction, botao, "Parando...", interaction.client.square.apps.stop)

    @ui.button(label="Reiniciar", style=discord.ButtonStyle.blurple)
    async def reiniciar(self, interaction: discord.Interaction, botao: ui.Button):
        await self.executar_acao(interaction, botao, "Reiniciando...", interaction.client.square.apps.restart)

    @ui.button(label="Deletar", style=discord.ButtonStyle.danger, emoji="🗑️", row=1)
    async def deletar(self, interaction: discord.Interaction, botao: ui.Button):
        await self.executar_acao(interaction, botao, "Deletando...", interaction.client.square.apps.delete)

    async def executar_acao(self, interaction: discord.Interaction, botao: ui.Button, label_temp: str, acao):
        for item in self.children:
            item.disabled = True
        botao.label = label_temp
        await interaction.response.edit_message(view=self)

        app_id = self.aplicacao["id"]
        await acao(app_id)

        if botao is self.deletar:
            await db.deletar_apps(interaction.user, [app_id])
            await interaction.delete_original_response()
            return

        status = await interaction.client.square.apps.status(app_id)
        await interaction.edit_original_response(
            embed=EmbedAplicacao(self.aplicacao, status), view=MenuAplicacao(self.aplicacao, status)
        )


class AtivacaoMenu(AvisaErros, ui.LayoutView):
    def __init__(self, discord_user: discord.abc.User, ativo: bool):
        super().__init__()
        header = ui.Section(
            ui.TextDisplay(f"## {discord_user.name}"), accessory=ui.Thumbnail(discord_user.display_avatar.url)
        )
        container = ui.Container(header, accent_colour=discord.Colour.green() if ativo else discord.Colour.red())

        if ativo:
            container.add_item(ui.TextDisplay("> Sua conta está ativada e pronta para uso! ✅"))
        else:
            botao_ativar = ui.Button(style=discord.ButtonStyle.green, label="Ativar")
            botao_ativar.callback = self.ativar_callback
            container.add_item(ui.Section(ui.TextDisplay("`Você ainda não ativou sua conta.`"), accessory=botao_ativar))

        self.add_item(container)

    async def ativar_callback(self, interaction: discord.Interaction):
        await interaction.response.defer()
        await interaction.delete_original_response()

        pagamento_url, referencia = await gerar_pagamento(interaction.user)

        pagamento_embed = discord.Embed(color=discord.Colour.red())
        pagamento_embed.description = f"## Conclua o pagamento no link abaixo:\n{pagamento_url}\n> O bot será ativado assim que detectarmos o pagamento! 😊"
        pagamento_msg = await interaction.followup.send(embed=pagamento_embed, ephemeral=True)

        if not await pagamento_aprovado(referencia):
            pagamento_embed.description = "Tempo limite de pagamento excedido ❌"
            await pagamento_msg.edit(embed=pagamento_embed)
            return

        await db.ativar_bot(interaction.user)
        pagamento_embed.description = "### Pagamento efetuado com sucesso! ✅"
        pagamento_embed.color = discord.Colour.green()
        await pagamento_msg.edit(embed=pagamento_embed)
