# Só um pagamento "approved" pode ativar o bot. Rode com: python test_pagamentos.py
import asyncio, os

os.environ.setdefault("MP_TOKEN", "teste")  # o SDK exige um token para ser criado
import pagamentos


class SdkFalso:
    def __init__(self, *buscas):
        self.buscas = list(buscas)

    def payment(self):
        return self

    def search(self, filtros):
        return {"response": {"results": self.buscas.pop(0)}}


def aprovado(*buscas) -> bool:
    pagamentos.sdk = SdkFalso(*buscas)
    return asyncio.run(pagamentos.pagamento_aprovado("ref", tentativas=len(buscas), intervalo=0))


def test_pagamento_aprovado():
    assert aprovado([], [{"status": "pending"}], [{"status": "approved"}])
    assert not aprovado([{"status": "pending"}], [{"status": "rejected"}], [])
    assert aprovado([{"status": "rejected"}, {"status": "approved"}])


if __name__ == "__main__":
    test_pagamento_aprovado()
    print("ok")
