from collections.abc import Iterable
from os import getenv
from discord.abc import User
from pymongo import AsyncMongoClient, ReturnDocument

# Cliente assíncrono do próprio pymongo: as consultas não travam o bot
mongo_client = AsyncMongoClient(
    getenv("DATABASE_URL"), tlsCAFile="certificate.pem", tlsCertificateKeyFile="certificate.pem"
)
colecao_usuarios = mongo_client["bot_manager"]["usuarios"]


async def obter_usuario(discord_user: User) -> dict:
    # Upsert atômico: cria o usuário na primeira consulta, sem corrida entre buscar e inserir
    return await colecao_usuarios.find_one_and_update(
        {"discord_id": discord_user.id},
        {"$setOnInsert": {"name": discord_user.name}},
        upsert=True,
        return_document=ReturnDocument.AFTER,
    )


async def enviar_app(discord_user: User, app_id: str, nome: str):
    await colecao_usuarios.update_one(
        {"discord_id": discord_user.id}, {"$push": {"apps": {"id": app_id, "name": nome}}}
    )


async def obter_apps(discord_user: User) -> list[dict]:
    usuario = await obter_usuario(discord_user)
    return usuario.get("apps", [])


async def deletar_apps(discord_user: User, app_ids: Iterable[str]):
    await colecao_usuarios.update_one(
        {"discord_id": discord_user.id}, {"$pull": {"apps": {"id": {"$in": list(app_ids)}}}}
    )


async def verificar_ativacao(discord_user: User) -> bool:
    usuario = await obter_usuario(discord_user)
    return usuario.get("ativo", False)


async def ativar_bot(discord_user: User):
    await colecao_usuarios.update_one({"discord_id": discord_user.id}, {"$set": {"ativo": True}}, upsert=True)
