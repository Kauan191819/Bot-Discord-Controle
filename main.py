"""
Bot.controle - Discord Bot for Expense Registration
Main entry point for the Discord bot that registers expenses to Google Sheets
"""

import os
import asyncio
import logging
from dotenv import load_dotenv
from bot import ExpenseBot, keep_alive # Importe keep_alive do bot.py

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

async def main():
    """Main function to start the bot"""
    try:
        # Get required environment variables
        discord_token = os.getenv('DISCORD_BOT_TOKEN')
        apps_script_url = os.getenv('GOOGLE_APPS_SCRIPT_URL')

        if not discord_token:
            logger.error("DISCORD_BOT_TOKEN não encontrado nas variáveis de ambiente")
            return

        if not apps_script_url:
            logger.error("GOOGLE_APPS_SCRIPT_URL não encontrado nas variáveis de ambiente")
            return

        # --- NOVO: Chamar a função keep_alive() aqui ---
        # Isso garante que o servidor Flask para o UptimeRobot inicie.
        logger.info("Iniciando servidor Flask para manter o bot ativo...")
        keep_alive() # Chamada para a função keep_alive() importada de bot.py
        # --- FIM DO NOVO CÓDIGO ---

        # Initialize and start the bot
        bot = ExpenseBot(apps_script_url)
        logger.info("Iniciando Bot.controle...")

        # Start the bot
        await bot.start(discord_token)

    except KeyboardInterrupt:
        logger.info("Bot interrompido pelo usuário")
    except Exception as e:
        logger.error(f"Erro fatal ao iniciar o bot: {e}")
    finally:
        logger.info("Bot finalizado")

if __name__ == "__main__":
    # Run the bot
    asyncio.run(main())
