"""
ExpenseBot - Discord Bot Class
Handles Discord interactions and expense registration
"""

import discord
from discord.ext import commands
import logging
import os # Importar para usar variáveis de ambiente
from flask import Flask
from threading import Thread

# Configuração do logger
logger = logging.getLogger(__name__)

class ExpenseBot(commands.Bot):
    def __init__(self, apps_script_url):
        # Configurar intents do bot
        intents = discord.Intents.default()
        intents.message_content = True # Necessário para ler mensagens normais se usar comandos de prefixo
        intents.members = True # Pode ser útil para algumas funcionalidades, se precisar

        # Inicializar o bot
        super().__init__(
            command_prefix='!', # Seu prefixo para comandos de texto (se ainda usar)
            intents=intents,
            help_command=None # Desabilita o comando de ajuda padrão do discord.py
        )
        self.apps_script_url = apps_script_url

    async def setup_hook(self):
        """Chamado quando o bot está iniciando e pronto para carregar extensões"""
        # Carregar o cog de comandos
        try:
            # O nome do arquivo do cog sem a extensão .py
            # Se a pasta for 'cogs', o caminho é 'cogs.expense_commands'
            await self.load_extension('cogs.expense_commands')
            logger.info("Cog 'cogs.expense_commands' carregado com sucesso.")
        except commands.ExtensionAlreadyLoaded:
            logger.info("Cog 'cogs.expense_commands' já estava carregado.")
        except Exception as e:
            logger.error(f"Erro ao carregar cog 'cogs.expense_commands': {e}")

        # A sincronização dos comandos slash é agora feita dentro do setup() do cog.
        # Não precisa chamar self.tree.sync() aqui novamente.

    async def on_ready(self):
        """Chamado quando o bot está pronto"""
        logger.info(f'{self.user} está online e pronto!')
        logger.info(f'Bot ID: {self.user.id}')

        # Definir status do bot
        activity = discord.Activity(
            type=discord.ActivityType.watching,
            name='suas despesas'
        )
        await self.change_presence(activity=activity)

    async def on_command_error(self, ctx, error):
        """Manipula erros de comando (para comandos de prefixo, se houver)"""
        # Este manipulador de erro é para comandos de prefixo (ex: !comando)
        # Comandos slash têm seus próprios manipuladores de erro via interaction.followup.send
        logger.error(f"Erro no comando de prefixo: {error}")

        if isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("❌ Parâmetros obrigatórios em falta.")
        elif isinstance(error, commands.BadArgument):
            await ctx.send("❌ Parâmetros inválidos.")
        else:
            await ctx.send("❌ Ocorreu um erro inesperado no comando de prefixo. Tente novamente mais tarde.")

# --- CÓDIGO PARA MANTER O BOT ATIVO COM UPTIME ROBOT ---
# Este pequeno servidor Flask serve para que o UptimeRobot possa "pingar"
# o seu Replit, evitando que a instância hiberne no plano gratuito.
app = Flask('')

@app.route('/')
def home():
    """Rota raiz que o UptimeRobot vai acessar."""
    return "Bot está online!"

def run_flask_server():
    """Inicia o servidor Flask em uma thread separada."""
    # Alterado: Usando a porta 80, que é mais comumente exposta pelo Replit
    # Se ainda tiver problemas, tente a porta 8000.
    app.run(host='0.0.0.0', port=80) 

def keep_alive():
    """Cria e inicia uma thread para o servidor Flask."""
    t = Thread(target=run_flask_server)
    t.start()
# --- FIM DO CÓDIGO PARA MANTER O BOT ATIVO ---


# --- CÓDIGO PARA RODAR O BOT PRINCIPALMENTE ---
if __name__ == "__main__":
    # É altamente recomendado usar variáveis de ambiente para tokens e URLs sensíveis.
    # No Replit, você pode configurar isso em 'Secrets'.
    apps_script_url = os.getenv("GOOGLE_APPS_SCRIPT_URL")
    bot_token = os.getenv("DISCORD_BOT_TOKEN")

    if not apps_script_url:
        logger.error("Variável de ambiente GOOGLE_APPS_SCRIPT_URL não configurada! Verifique seus Secrets no Replit.")
        exit(1)
    if not bot_token:
        logger.error("Variável de ambiente DISCORD_BOT_TOKEN não configurada! Verifique seus Secrets no Replit.")
        exit(1)

    # Chame a função keep_alive() ANTES de iniciar o bot do Discord,
    # para garantir que o servidor Flask esteja rodando.
    keep_alive()

    # Inicializar e rodar o bot do Discord
    bot = ExpenseBot(apps_script_url=apps_script_url)
    bot.run(bot_token)