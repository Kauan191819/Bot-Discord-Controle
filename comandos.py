import discord
from discord import app_commands
from discord.ext import commands
import logging
import aiohttp
from datetime import datetime
import asyncio

logger = logging.getLogger(__name__)

# Crie uma classe para os seus comandos, herdando de commands.Cog
class ExpenseCommands(commands.Cog):
    def __init__(self, bot, apps_script_url):
        self.bot = bot
        self.apps_script_url = apps_script_url

    # --- SEU COMANDO /REGISTRAR ---
    @app_commands.command(
        name="registrar",
        description="Registra uma nova despesa na planilha."
    )
    @app_commands.describe(
        descricao="Descrição da despesa (ex: 'anel')",
        valor="Valor total da despesa (ex: '200.00' ou '200.00')",
        parcelado="Se é parcelado ('sim' ou 'não')",
        parcelas="Número de parcelas (0 se não for parcelado)",
        mes_compra="Mês da compra no formato YYYY-MM (ex: '2025-09')"
    )
    async def registrar_despesa(
        self,
        interaction: discord.Interaction,
        descricao: str,
        valor: str,
        parcelado: str,
        parcelas: int,
        mes_compra: str
    ):
        await interaction.response.defer()

        try:
            formatted_data = {
                'descricao': descricao,
                'valor': valor.replace(',', '.'),
                'parcelado': parcelado.lower() == 'sim',
                'parcelas': parcelas,
                'mes_compra': mes_compra
            }

            success, message = await self.send_to_apps_script(formatted_data)

            if success:
                embed = discord.Embed(
                    title="✅ Despesa Registrada com Sucesso!",
                    color=discord.Color.green(),
                    timestamp=datetime.now()
                )
                embed.add_field(name="Descrição", value=formatted_data['descricao'], inline=True)
                embed.add_field(name="Valor", value=f"R$ {formatted_data['valor']}", inline=True)
                embed.add_field(name="Parcelado", value="Sim" if formatted_data['parcelado'] else "Não", inline=True)
                embed.add_field(name="Parcelas", value=str(formatted_data['parcelas']), inline=True)
                embed.add_field(name="Mês da Compra", value=formatted_data['mes_compra'], inline=True)
                embed.set_footer(text=f"Registrado por {interaction.user.display_name}")
                await interaction.followup.send(embed=embed)
                logger.info(f"Despesa registrada por {interaction.user}: {descricao} - R$ {valor}")
            else:
                await interaction.followup.send(f"❌ Erro ao registrar despesa: {message}")
                logger.error(f"Erro ao registrar despesa: {message}")
        except Exception as e:
            logger.error(f"Erro no comando registrar: {e}")
            await interaction.followup.send("❌ Ocorreu um erro interno. Tente novamente mais tarde.")

    # --- FUNÇÃO PARA ENVIAR PARA O APPS SCRIPT ---
    async def send_to_apps_script(self, data):
        # O resto do seu código desta função
        try:
            async with aiohttp.ClientSession() as session:
                payload = {'action': 'addExpense', 'data': data}
                headers = {'Content-Type': 'application/json'}
                timeout = aiohttp.ClientTimeout(total=30)
                async with session.post(self.apps_script_url, json=payload, headers=headers, timeout=timeout) as response:
                    if response.status == 200:
                        result = await response.json()
                        if result.get('success'):
                            return True, result.get('message', 'Despesa registrada com sucesso!')
                        else:
                            return False, result.get('error', 'Erro desconhecido do Apps Script')
                    else:
                        error_text = await response.text()
                        return False, f"Erro HTTP {response.status}: {error_text}"
        except Exception as e:
            return False, f"Erro inesperado: {str(e)}"

    # --- COMANDO /AJUDA ---
    @app_commands.command(
        name="ajuda",
        description="Mostra informações sobre como usar o bot"
    )
    async def ajuda(self, interaction: discord.Interaction):
        # O restante do seu código da função ajuda
        embed = discord.Embed(title="🤖 Bot.controle - Ajuda", description="Bot para registro de despesas...", color=discord.Color.blue())
        # ... (seu código dos fields)
        await interaction.response.send_message(embed=embed)

# Função de configuração para o bot carregar o cog
async def setup(bot):
    await bot.add_cog(ExpenseCommands(bot, bot.apps_script_url))
    bot.tree.clear_commands() # Limpa os comandos para uma sincronização limpa
    synced = await bot.tree.sync()
    logger.info(f"Sincronizados {len(synced)} comando(s) slash")