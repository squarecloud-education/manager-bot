import asyncio, uuid
from os import getenv
import mercadopago
from discord.abc import User

PRECO_ATIVACAO = 50

sdk = mercadopago.SDK(getenv("MP_TOKEN"))


async def gerar_pagamento(discord_user: User) -> tuple[str, str]:
    # uuid evita que dois pagamentos do mesmo usuário tenham a mesma referência
    referencia = f"{discord_user.id}_{uuid.uuid4().hex}"

    preferencia_config = {
        "items": [
            {
                "title": "Ativação de Bot Manager",
                "description": "Ativa o bot",
                "quantity": 1,
                "currency_id": "BRL",
                "unit_price": PRECO_ATIVACAO,
            }
        ],
        "external_reference": referencia,
    }

    # O SDK do Mercado Pago é síncrono: roda em outra thread para não travar o bot
    resultado = await asyncio.to_thread(sdk.preference().create, preferencia_config)
    return resultado["response"]["init_point"], referencia


async def pagamento_aprovado(referencia: str, tentativas: int = 20, intervalo: int = 15) -> bool:
    for _ in range(tentativas):
        await asyncio.sleep(intervalo)
        busca = await asyncio.to_thread(sdk.payment().search, {"external_reference": referencia})
        # Só "approved" ativa: "pending" (Pix/boleto em aberto) e "rejected" não contam
        if any(pagamento.get("status") == "approved" for pagamento in busca["response"].get("results", [])):
            return True

    return False
