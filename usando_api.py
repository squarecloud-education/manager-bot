import asyncio, os
from dotenv import load_dotenv
from squarecloud import AsyncSquareCloud

load_dotenv(".env")
SQUARE_KEY = os.getenv("SQUARE_KEY")


async def main():
    async with AsyncSquareCloud(SQUARE_KEY) as client:
        # conta = await client.account.me()
        # print(conta["applications"])

        # app_status = await client.apps.status("cda1f1c214414f45ae219134a0ba37d7")
        # print(app_status["cpu"])
        # print(app_status["network"])
        # print(app_status["storage"])
        # print(app_status["uptime"])
        # await client.apps.restart("cda1f1c214414f45ae219134a0ba37d7")
        await client.apps.create("main.zip")


asyncio.run(main())
