import discord
from discord.ext import commands
from discord import app_commands
import os
import asyncio
from typing import List
from flask import Flask
from threading import Thread

# Configuração do bot
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# Sistema de keep-alive para Replit
app = Flask('')

@app.route('/')
def home():
    return "Bot está online!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# Classe para armazenar configurações
class ServerConfig:
    def __init__(self):
        self.categories = []
        self.smart_roles = False
        self.auto_role = False
        self.language = "pt"

# View para seleção de categorias
class CategoryView(discord.ui.View):
    def __init__(self, config: ServerConfig):
        super().__init__(timeout=300)
        self.config = config
        self.selected = []

    @discord.ui.button(label="🎮 Games/Jogos", style=discord.ButtonStyle.secondary, custom_id="games")
    async def games_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if "games" in self.selected:
            self.selected.remove("games")
            button.style = discord.ButtonStyle.secondary
        else:
            self.selected.append("games")
            button.style = discord.ButtonStyle.success
        await interaction.response.edit_message(view=self)

    @discord.ui.button(label="💰 Vendas", style=discord.ButtonStyle.secondary, custom_id="vendas")
    async def vendas_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if "vendas" in self.selected:
            self.selected.remove("vendas")
            button.style = discord.ButtonStyle.secondary
        else:
            self.selected.append("vendas")
            button.style = discord.ButtonStyle.success
        await interaction.response.edit_message(view=self)

    @discord.ui.button(label="💬 Conversas", style=discord.ButtonStyle.secondary, custom_id="conversas")
    async def conversas_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if "conversas" in self.selected:
            self.selected.remove("conversas")
            button.style = discord.ButtonStyle.secondary
        else:
            self.selected.append("conversas")
            button.style = discord.ButtonStyle.success
        await interaction.response.edit_message(view=self)

    @discord.ui.button(label="📢 Divulgação", style=discord.ButtonStyle.secondary, custom_id="divulgacao")
    async def divulgacao_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if "divulgacao" in self.selected:
            self.selected.remove("divulgacao")
            button.style = discord.ButtonStyle.secondary
        else:
            self.selected.append("divulgacao")
            button.style = discord.ButtonStyle.success
        await interaction.response.edit_message(view=self)

    @discord.ui.button(label="✅ Enviar", style=discord.ButtonStyle.primary, custom_id="submit", row=1)
    async def submit_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.selected:
            await interaction.response.send_message("❌ Selecione pelo menos uma categoria!", ephemeral=True)
            return
        
        self.config.categories = self.selected
        
        # Próxima pergunta: Cargos Inteligentes
        embed = discord.Embed(
            title="⚙️ Configuração do Servidor",
            description="**Quer Criação de Cargos Inteligentes?**\n\nIsso criará cargos automáticos com permissões configuradas.",
            color=discord.Color.blue()
        )
        
        view = SmartRolesView(self.config)
        await interaction.response.edit_message(embed=embed, view=view)
        self.stop()

# View para cargos inteligentes
class SmartRolesView(discord.ui.View):
    def __init__(self, config: ServerConfig):
        super().__init__(timeout=300)
        self.config = config

    @discord.ui.button(label="✅ Sim", style=discord.ButtonStyle.success, custom_id="yes")
    async def yes_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.config.smart_roles = True
        await self.next_question(interaction)

    @discord.ui.button(label="❌ Não", style=discord.ButtonStyle.danger, custom_id="no")
    async def no_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.config.smart_roles = False
        await self.next_question(interaction)

    async def next_question(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="⚙️ Configuração do Servidor",
            description="**Quer Sistema Inteligente de Auto Role?**\n\nNovos membros precisarão reagir para ter acesso ao servidor.",
            color=discord.Color.blue()
        )
        
        view = AutoRoleView(self.config)
        await interaction.response.edit_message(embed=embed, view=view)
        self.stop()

# View para auto role
class AutoRoleView(discord.ui.View):
    def __init__(self, config: ServerConfig):
        super().__init__(timeout=300)
        self.config = config

    @discord.ui.button(label="✅ Sim", style=discord.ButtonStyle.success, custom_id="yes")
    async def yes_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.config.auto_role = True
        await self.create_server(interaction)

    @discord.ui.button(label="❌ Não", style=discord.ButtonStyle.danger, custom_id="no")
    async def no_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.config.auto_role = False
        await self.create_server(interaction)

    async def create_server(self, interaction: discord.Interaction):
        await interaction.response.defer()
        
        guild = interaction.guild
        
        # Mensagem de progresso
        progress_embed = discord.Embed(
            title="🔧 Configurando Servidor...",
            description="Por favor aguarde, estou configurando tudo para você!",
            color=discord.Color.orange()
        )
        await interaction.followup.send(embed=progress_embed)

        try:
            # Deletar canais e categorias existentes (exceto o canal atual)
            current_channel = interaction.channel
            for channel in guild.channels:
                if channel != current_channel:
                    try:
                        await channel.delete()
                    except:
                        pass

            # Criar cargos se habilitado
            roles = {}
            if self.config.smart_roles:
                roles = await self.create_smart_roles(guild)

            # Criar estrutura do servidor
            await self.create_server_structure(guild, roles)

            # Deletar o canal atual por último
            try:
                await current_channel.delete()
            except:
                pass

            # Enviar mensagem de conclusão no primeiro canal de texto
            text_channels = [c for c in guild.text_channels]
            if text_channels:
                success_embed = discord.Embed(
                    title="✅ Servidor Configurado!",
                    description=f"Seu servidor foi configurado com sucesso!\n\n**Categorias:** {', '.join(self.config.categories)}\n**Cargos Inteligentes:** {'Sim' if self.config.smart_roles else 'Não'}\n**Auto Role:** {'Sim' if self.config.auto_role else 'Não'}",
                    color=discord.Color.green()
                )
                await text_channels[0].send(embed=success_embed)

        except Exception as e:
            error_embed = discord.Embed(
                title="❌ Erro",
                description=f"Ocorreu um erro: {str(e)}",
                color=discord.Color.red()
            )
            await interaction.followup.send(embed=error_embed)

        self.stop()

    async def create_smart_roles(self, guild):
        roles = {}
        
        # Cargo Não Verificado
        roles['nao_verificado'] = await guild.create_role(
            name="🔒 Não Verificado",
            color=discord.Color.dark_gray(),
            permissions=discord.Permissions(view_channel=False)
        )
        
        # Cargo Verificado/Membro
        roles['membro'] = await guild.create_role(
            name="✅ Membro",
            color=discord.Color.green(),
            permissions=discord.Permissions(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
                connect=True,
                speak=True
            )
        )
        
        # Se tiver vendas
        if "vendas" in self.config.categories:
            roles['vendedor'] = await guild.create_role(
                name="💰 Vendedor",
                color=discord.Color.gold(),
                permissions=discord.Permissions(
                    view_channel=True,
                    send_messages=True,
                    embed_links=True,
                    attach_files=True
                )
            )
            roles['comprador'] = await guild.create_role(
                name="🛒 Comprador",
                color=discord.Color.blue()
            )
        
        # Cargo Support
        roles['support'] = await guild.create_role(
            name="🛠️ Support",
            color=discord.Color.purple(),
            permissions=discord.Permissions(
                manage_messages=True,
                kick_members=True,
                mute_members=True
            )
        )
        
        # Cargo Admin
        roles['admin'] = await guild.create_role(
            name="⚡ Admin",
            color=discord.Color.red(),
            permissions=discord.Permissions(
                administrator=True
            )
        )
        
        return roles

    async def create_server_structure(self, guild, roles):
        # CATEGORIA PRINCIPAL (Auto Role)
        if self.config.auto_role:
            cat_principal = await guild.create_category("📋 INÍCIO")
            
            # Configurar permissões da categoria
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(view_channel=False),
                roles.get('nao_verificado'): discord.PermissionOverwrite(
                    view_channel=True,
                    send_messages=False,
                    add_reactions=False
                )
            }
            
            await cat_principal.edit(overwrites=overwrites)
            
            # Canal de verificação
            verificacao = await cat_principal.create_text_channel("✅-verificação")
            
            # Enviar mensagem de verificação
            embed = discord.Embed(
                title="🔐 Verificação",
                description="Reaja com ✅ para ter acesso ao servidor!",
                color=discord.Color.blue()
            )
            msg = await verificacao.send(embed=embed)
            await msg.add_reaction("✅")
            
            # Salvar ID da mensagem para o sistema de reação
            # (você precisará de um banco de dados para produção)

        # CATEGORIA INFORMAÇÕES
        cat_info = await guild.create_category("📢 INFORMAÇÕES")
        
        overwrites_info = {
            guild.default_role: discord.PermissionOverwrite(
                send_messages=False,
                view_channel=True
            )
        }
        if self.config.smart_roles and roles.get('nao_verificado'):
            overwrites_info[roles['nao_verificado']] = discord.PermissionOverwrite(view_channel=False)
        
        await cat_info.edit(overwrites=overwrites_info)
        await cat_info.create_text_channel("📜-regras")
        await cat_info.create_text_channel("📣-anúncios")
        await cat_info.create_text_channel("🎉-novidades")

        # CATEGORIAS BASEADAS NAS ESCOLHAS
        if "games" in self.config.categories:
            await self.create_games_category(guild, roles)
        
        if "vendas" in self.config.categories:
            await self.create_vendas_category(guild, roles)
        
        if "conversas" in self.config.categories:
            await self.create_conversas_category(guild, roles)
        
        if "divulgacao" in self.config.categories:
            await self.create_divulgacao_category(guild, roles)

        # CATEGORIA MÍDIAS
        cat_midia = await guild.create_category("🖼️ MÍDIAS")
        overwrites_midia = {
            guild.default_role: discord.PermissionOverwrite(
                send_messages=False,
                attach_files=True,
                embed_links=True
            )
        }
        if self.config.smart_roles and roles.get('nao_verificado'):
            overwrites_midia[roles['nao_verificado']] = discord.PermissionOverwrite(view_channel=False)
        
        await cat_midia.edit(overwrites=overwrites_midia)
        await cat_midia.create_text_channel("📸-fotos")
        await cat_midia.create_text_channel("🎥-vídeos")
        await cat_midia.create_text_channel("🎨-artes")

    async def create_games_category(self, guild, roles):
        cat_games = await guild.create_category("🎮 GAMES")
        
        overwrites = {}
        if self.config.smart_roles and roles.get('nao_verificado'):
            overwrites[roles['nao_verificado']] = discord.PermissionOverwrite(view_channel=False)
        
        await cat_games.edit(overwrites=overwrites)
        await cat_games.create_text_channel("💬-chat-geral")
        await cat_games.create_text_channel("🎯-procurando-time")
        await cat_games.create_text_channel("🏆-conquistas")
        await cat_games.create_voice_channel("🎮 Gaming 1")
        await cat_games.create_voice_channel("🎮 Gaming 2")

    async def create_vendas_category(self, guild, roles):
        cat_vendas = await guild.create_category("💰 VENDAS")
        
        overwrites = {}
        if self.config.smart_roles and roles.get('nao_verificado'):
            overwrites[roles['nao_verificado']] = discord.PermissionOverwrite(view_channel=False)
        
        await cat_vendas.edit(overwrites=overwrites)
        await cat_vendas.create_text_channel("🛍️-produtos")
        await cat_vendas.create_text_channel("⭐-avaliações")
        await cat_vendas.create_text_channel("💳-pagamentos")
        await cat_vendas.create_text_channel("🎫-tickets")

    async def create_conversas_category(self, guild, roles):
        cat_conversas = await guild.create_category("💬 CONVERSAS")
        
        overwrites = {}
        if self.config.smart_roles and roles.get('nao_verificado'):
            overwrites[roles['nao_verificado']] = discord.PermissionOverwrite(view_channel=False)
        
        await cat_conversas.edit(overwrites=overwrites)
        await cat_conversas.create_text_channel("💭-chat-geral")
        await cat_conversas.create_text_channel("🎭-off-topic")
        await cat_conversas.create_text_channel("😂-memes")
        await cat_conversas.create_voice_channel("🔊 Voz Geral")
        await cat_conversas.create_voice_channel("🎵 Música")

    async def create_divulgacao_category(self, guild, roles):
        cat_divulgacao = await guild.create_category("📢 DIVULGAÇÃO")
        
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(
                send_messages=True,
                view_channel=True
            )
        }
        if self.config.smart_roles and roles.get('nao_verificado'):
            overwrites[roles['nao_verificado']] = discord.PermissionOverwrite(view_channel=False)
        
        await cat_divulgacao.edit(overwrites=overwrites)
        await cat_divulgacao.create_text_channel("📣-divulgue-aqui")
        await cat_divulgacao.create_text_channel("🤝-parcerias")
        await cat_divulgacao.create_text_channel("🎁-sorteios")

# Comando principal
@bot.tree.command(name="configure", description="Configure seu servidor automaticamente")
async def configure(interaction: discord.Interaction):
    # Verificar permissões
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ Você precisa ser administrador para usar este comando!", ephemeral=True)
        return

    config = ServerConfig()
    
    embed = discord.Embed(
        title="🎨 Configuração do Servidor",
        description="**De que você quer seu servidor?**\n\nSelecione uma ou mais categorias abaixo:",
        color=discord.Color.blue()
    )
    
    view = CategoryView(config)
    await interaction.response.send_message(embed=embed, view=view)

# Sistema de Auto Role (reagir à mensagem)
@bot.event
async def on_raw_reaction_add(payload):
    if payload.member.bot:
        return
    
    guild = bot.get_guild(payload.guild_id)
    channel = guild.get_channel(payload.channel_id)
    
    # Verificar se é no canal de verificação
    if channel.name == "✅-verificação" and str(payload.emoji) == "✅":
        # Remover cargo não verificado
        nao_verificado = discord.utils.get(guild.roles, name="🔒 Não Verificado")
        membro_role = discord.utils.get(guild.roles, name="✅ Membro")
        
        if nao_verificado and membro_role:
            member = payload.member
            await member.remove_roles(nao_verificado)
            await member.add_roles(membro_role)
            
            # Enviar DM de boas-vindas
            try:
                embed = discord.Embed(
                    title="✅ Verificado!",
                    description=f"Bem-vindo(a) ao **{guild.name}**!\n\nAgora você tem acesso completo ao servidor!",
                    color=discord.Color.green()
                )
                await member.send(embed=embed)
            except:
                pass

# Evento de novo membro (adicionar cargo não verificado)
@bot.event
async def on_member_join(member):
    nao_verificado = discord.utils.get(member.guild.roles, name="🔒 Não Verificado")
    if nao_verificado:
        await member.add_roles(nao_verificado)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f'✅ Bot online como {bot.user}')
    print(f'🔗 Em {len(bot.guilds)} servidor(es)')

# Iniciar o bot
if __name__ == "__main__":
    keep_alive()  # Manter o bot online no Replit
    
    # Pegar token do ambiente (Secrets no Replit ou Vertra)
    TOKEN = os.getenv('DISCORD_TOKEN')
    
    if not TOKEN:
        print("❌ ERRO: Token não encontrado!")
        print("📝 Adicione DISCORD_TOKEN nos Secrets")
    else:
        bot.run(TOKEN)