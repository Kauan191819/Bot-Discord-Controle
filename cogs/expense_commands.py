import discord
from discord import app_commands
from discord.ext import commands
import logging
import aiohttp
from datetime import datetime
import asyncio
import os # Adicionado para usar GUILD_ID de variável de ambiente

# Configuração do logger
logger = logging.getLogger(__name__)

# Crie uma classe para os seus comandos, herdando de commands.Cog
class ExpenseCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.apps_script_url = bot.apps_script_url

    # --- SEU COMANDO /REGISTRAR ---
    @app_commands.command(
        name="registrar",
        description="Registra uma nova despesa na planilha."
    )
    @app_commands.describe(
        descricao="Descrição da despesa (ex: 'anel')",
        valor="Valor total da despesa (ex: '200.00' ou '200,00')",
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
        """Register a new expense in the spreadsheet"""
        await interaction.response.defer()

        try:
            # Validação simples (se você não tiver DataValidator)
            if not descricao or not valor or not parcelado or not mes_compra:
                await interaction.followup.send("❌ Todos os campos obrigatórios devem ser preenchidos.")
                return

            # Formatação simples (se você não tiver DataFormatter)
            formatted_data = {
                'descricao': descricao,
                'valor': valor.replace(',', '.'), # Substitui vírgula por ponto para decimais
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
        """Send expense data to Google Apps Script"""
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    'action': 'addExpense',
                    'data': data
                }

                headers = {
                    'Content-Type': 'application/json'
                }

                timeout = aiohttp.ClientTimeout(total=30)
                async with session.post(
                    self.apps_script_url,
                    json=payload,
                    headers=headers,
                    timeout=timeout
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        if result.get('success'):
                            return True, result.get('message', 'Despesa registrada com sucesso!')
                        else:
                            return False, result.get('error', 'Erro desconhecido do Apps Script')
                    else:
                        error_text = await response.text()
                        return False, f"Erro HTTP {response.status}: {error_text}"

        except asyncio.TimeoutError:
            return False, "Timeout ao conectar com o Google Apps Script"
        except aiohttp.ClientError as e:
            return False, f"Erro de conexão: {str(e)}"
        except Exception as e:
            return False, f"Erro inesperado: {str(e)}"

    # --- COMANDO /AJUDA ---
    @app_commands.command(
        name="ajuda",
        description="Mostra informações sobre como usar o bot"
    )
    async def ajuda(self, interaction: discord.Interaction):
        """Show help information"""
        embed = discord.Embed(
            title="🤖 Bot.controle - Ajuda",
            description="Bot para registro de despesas na planilha Google Sheets",
            color=discord.Color.blue()
        )

        embed.add_field(
            name="📝 Comando Principal",
            value="`/registrar` - Registra uma nova despesa",
            inline=False
        )

        embed.add_field(
            name="📋 Parâmetros do /registrar",
            value=(
                "• **descrição**: Descrição da despesa (ex: 'anel')\n"
                "• **valor**: Valor em reais (ex: '200,00')\n"
                "• **parcelado**: 'sim' ou 'não'\n"
                "• **parcelas**: Número de parcelas (0 se não parcelado)\n"
                "• **mes_compra**: Formato YYYY-MM (ex: '2025-09')"
            ),
            inline=False
        )

        embed.add_field(
            name="💡 Exemplo de Uso",
            value="`/registrar descrição:anel valor:200,00 parcelado:sim parcelas:10 mes_compra:2025-09`",
            inline=False
        )

        embed.add_field(
            name="📊 Integração",
            value="Os dados são enviados automaticamente para sua planilha Google Sheets na aba 'Controle Financeiro'",
            inline=False
        )

        embed.set_footer(text="Bot.controle v1.0")

        await interaction.response.send_message(embed=embed)

    # --- COMANDO /STATUS ---
    @app_commands.command(
        name="status",
        description="Verifica o status da conexão com o Google Sheets"
    )
    async def status(self, interaction: discord.Interaction):
        """Check connection status with Google Sheets"""
        await interaction.response.defer()

        try:
            # Test connection to Apps Script
            async with aiohttp.ClientSession() as session:
                test_payload = {'action': 'ping'}

                timeout = aiohttp.ClientTimeout(total=10)
                async with session.post(
                    self.apps_script_url,
                    json=test_payload,
                    timeout=timeout
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        if result.get('success'):
                            embed = discord.Embed(
                                title="✅ Status: Online",
                                description="Conexão com Google Sheets funcionando normalmente",
                                color=discord.Color.green()
                            )
                        else:
                            embed = discord.Embed(
                                title="⚠️ Status: Parcial",
                                description="Conexão estabelecida, mas há problemas no Apps Script",
                                color=discord.Color.orange()
                            )
                    else:
                        embed = discord.Embed(
                            title="❌ Status: Offline",
                            description=f"Erro de conexão (HTTP {response.status})",
                            color=discord.Color.red()
                        )

        except Exception as e:
            embed = discord.Embed(
                title="❌ Status: Erro",
                description=f"Não foi possível verificar o status: {str(e)}",
                color=discord.Color.red()
            )

        await interaction.followup.send(embed=embed)

    # --- COMANDO TEMPORÁRIO PARA SINCRONIZAÇÃO MANUAL ---
    # Este comando é útil para depuração. Pode ser removido quando tudo estiver funcionando.
    @app_commands.command(
        name="sync",
        description="Sincroniza os comandos de slash do bot."
    )
    @app_commands.describe(
        guild_id="Opcional: ID do servidor para sincronizar (deixe vazio para global ou para o ID padrão)."
    )
    async def sync_commands(self, interaction: discord.Interaction, guild_id: str = None):
        if not await self.bot.is_owner(interaction.user):
            await interaction.response.send_message("Você não tem permissão para usar este comando.", ephemeral=True)
            return

        try:
            if guild_id:
                target_guild = discord.Object(id=int(guild_id))
                self.bot.tree.copy_global_commands(guild=target_guild) # Copia os comandos globais para o servidor
                synced = await self.bot.tree.sync(guild=target_guild)
                await interaction.response.send_message(f"Comandos sincronizados para o servidor {guild_id}: {len(synced)}", ephemeral=True)
            else:
                # Sincroniza globalmente, o que pode levar mais tempo
                synced = await self.bot.tree.sync()
                await interaction.response.send_message(f"Comandos sincronizados globalmente: {len(synced)}", ephemeral=True)
            logger.info(f"Comandos sincronizados por {interaction.user.name} ({interaction.user.id}).")
        except Exception as e:
            logger.error(f"Erro ao sincronizar comandos via /sync: {e}")
            await interaction.response.send_message(f"Erro ao sincronizar comandos: {e}", ephemeral=True)


# Função de configuração para o bot carregar o cog
async def setup(bot):
    await bot.add_cog(ExpenseCommands(bot))
    logger.info("Cog ExpenseCommands adicionado.")

    # Sincronização de comandos na inicialização do cog
    # Removi o bot.tree.clear_commands() daqui para não apagar globalmente toda vez,
    # mas o comando /sync manual pode ser usado para isso.
    try:
        # Tenta sincronizar com um guild específico se GUILD_ID estiver nas variáveis de ambiente
        guild_id_env = os.getenv("GUILD_ID")
        if guild_id_env:
            guild = discord.Object(id=int(guild_id_env))
            synced = await bot.tree.sync(guild=guild)
            logger.info(f"Sincronizados {len(synced)} comando(s) slash para o servidor {guild_id_env}.")
        else:
            # Caso contrário, sincroniza globalmente (pode levar mais tempo para aparecer)
            synced = await bot.tree.sync()
            logger.info(f"Sincronizados {len(synced)} comando(s) slash globalmente.")
    except Exception as e:
        logger.error(f"Erro na sincronização inicial de comandos: {e}")