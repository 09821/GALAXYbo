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
    return "Bot está online! 🚀"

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
        self.guild = None
        self.user = None

# View para seleção de categorias
class CategoryView(discord.ui.View):
    def __init__(self, config: ServerConfig):
        super().__init__(timeout=None)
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
            description="**Quer Criação de Cargos Inteligentes?**\n\nIsso criará cargos automáticos com permissões configuradas para:\n• Não verificado\n• Verificado/Membro\n• Vendedor e Comprador (se tiver vendas)\n• Support\n• Admin\n• Dono",
            color=discord.Color.blue()
        )
        
        view = SmartRolesView(self.config)
        await interaction.response.edit_message(embed=embed, view=view)
        self.stop()

# View para cargos inteligentes
class SmartRolesView(discord.ui.View):
    def __init__(self, config: ServerConfig):
        super().__init__(timeout=None)
        self.config = config

    @discord.ui.button(label="✅ Sim", style=discord.ButtonStyle.success, custom_id="smart_yes")
    async def yes_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.config.smart_roles = True
        await self.next_question(interaction)

    @discord.ui.button(label="❌ Não", style=discord.ButtonStyle.danger, custom_id="smart_no")
    async def no_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.config.smart_roles = False
        await self.next_question(interaction)

    async def next_question(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="⚙️ Configuração do Servidor",
            description="**Quer Sistema Inteligente de Auto Role?**\n\nNovos membros precisarão reagir com ✅ em um canal de verificação para ter acesso ao servidor.",
            color=discord.Color.blue()
        )
        
        view = AutoRoleView(self.config)
        await interaction.response.edit_message(embed=embed, view=view)
        self.stop()

# View para auto role
class AutoRoleView(discord.ui.View):
    def __init__(self, config: ServerConfig):
        super().__init__(timeout=None)
        self.config = config

    @discord.ui.button(label="✅ Sim", style=discord.ButtonStyle.success, custom_id="auto_yes")
    async def yes_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.config.auto_role = True
        await self.start_creation(interaction)

    @discord.ui.button(label="❌ Não", style=discord.ButtonStyle.danger, custom_id="auto_no")
    async def no_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.config.auto_role = False
        await self.start_creation(interaction)

    async def start_creation(self, interaction: discord.Interaction):
        # Responder imediatamente para evitar timeout
        await interaction.response.defer(ephemeral=False)
        
        guild = interaction.guild
        self.config.guild = guild
        self.config.user = interaction.user
        
        # Mensagem de progresso
        progress_embed = discord.Embed(
            title="🔧 Configurando Servidor...",
            description="⏳ Por favor aguarde, estou configurando tudo para você!\n\n**Isso pode levar alguns minutos.**",
            color=discord.Color.orange()
        )
        progress_msg = await interaction.followup.send(embed=progress_embed)

        try:
            # Criar estrutura
            await self.create_server_structure(guild, progress_msg)

        except discord.errors.NotFound:
            # Mensagem foi deletada, ignorar
            pass
        except Exception as e:
            try:
                error_embed = discord.Embed(
                    title="❌ Erro na Configuração",
                    description=f"Ocorreu um erro: {str(e)}\n\nTente novamente!",
                    color=discord.Color.red()
                )
                await interaction.followup.send(embed=error_embed)
            except:
                print(f"Erro: {e}")

        self.stop()

    async def create_server_structure(self, guild, progress_msg):
        # Atualizar progresso
        try:
            await progress_msg.edit(embed=discord.Embed(
                title="🔧 Configurando Servidor...",
                description="📝 Criando cargos...",
                color=discord.Color.orange()
            ))
        except:
            pass

        # Criar cargos se habilitado
        roles = {}
        if self.config.smart_roles:
            roles = await self.create_smart_roles(guild)

        # Atualizar progresso
        try:
            await progress_msg.edit(embed=discord.Embed(
                title="🔧 Configurando Servidor...",
                description="🗑️ Limpando canais antigos...",
                color=discord.Color.orange()
            ))
        except:
            pass

        # Guardar o canal onde está a mensagem de progresso
        progress_channel = progress_msg.channel

        # Deletar todos os canais EXCETO o canal de progresso
        for channel in guild.channels:
            if channel.id != progress_channel.id:
                try:
                    await channel.delete()
                    await asyncio.sleep(0.5)  # Evitar rate limit
                except Exception as e:
                    print(f"Erro ao deletar canal {channel.name}: {e}")

        # Atualizar progresso
        try:
            await progress_msg.edit(embed=discord.Embed(
                title="🔧 Configurando Servidor...",
                description="🏗️ Criando estrutura do servidor...",
                color=discord.Color.orange()
            ))
        except:
            pass

        # Criar toda estrutura
        welcome_channel = await self.build_server(guild, roles)

        # Atualizar progresso
        try:
            await progress_msg.edit(embed=discord.Embed(
                title="🔧 Configurando Servidor...",
                description="✅ Finalizando...",
                color=discord.Color.green()
            ))
        except:
            pass

        await asyncio.sleep(1)

        # Deletar canal de progresso
        try:
            await progress_channel.delete()
        except:
            pass

        # Enviar mensagem de conclusão no canal de boas-vindas ou primeiro canal
        if welcome_channel:
            success_embed = discord.Embed(
                title="✅ Servidor Configurado com Sucesso!",
                description=f"🎉 Seu servidor **{guild.name}** foi configurado!\n\n"
                           f"**📋 Configurações:**\n"
                           f"• Categorias: {', '.join(self.config.categories).title()}\n"
                           f"• Cargos Inteligentes: {'✅ Sim' if self.config.smart_roles else '❌ Não'}\n"
                           f"• Auto Role: {'✅ Sim' if self.config.auto_role else '❌ Não'}\n\n"
                           f"**👤 Configurado por:** {self.config.user.mention}",
                color=discord.Color.green()
            )
            success_embed.set_footer(text="Aproveite seu novo servidor! 🚀")
            await welcome_channel.send(embed=success_embed)

    async def create_smart_roles(self, guild):
        roles = {}
        
        # Cargo Não Verificado (fica invisível)
        roles['nao_verificado'] = await guild.create_role(
            name="🔒 Não Verificado",
            color=discord.Color.from_rgb(54, 57, 63),
            permissions=discord.Permissions.none()
        )
        await asyncio.sleep(0.3)
        
        # Cargo Verificado/Membro
        roles['membro'] = await guild.create_role(
            name="✅ Membro",
            color=discord.Color.green(),
            permissions=discord.Permissions(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
                connect=True,
                speak=True,
                use_voice_activation=True,
                add_reactions=True,
                embed_links=True,
                attach_files=True,
                read_messages=True
            )
        )
        await asyncio.sleep(0.3)
        
        # Se tiver vendas
        if "vendas" in self.config.categories:
            roles['vendedor'] = await guild.create_role(
                name="💰 Vendedor",
                color=discord.Color.gold(),
                permissions=discord.Permissions(
                    view_channel=True,
                    send_messages=True,
                    embed_links=True,
                    attach_files=True,
                    read_message_history=True
                )
            )
            await asyncio.sleep(0.3)
            
            roles['comprador'] = await guild.create_role(
                name="🛒 Comprador",
                color=discord.Color.blue(),
                permissions=discord.Permissions(
                    view_channel=True,
                    send_messages=True,
                    read_message_history=True
                )
            )
            await asyncio.sleep(0.3)
        
        # Cargo Support
        roles['support'] = await guild.create_role(
            name="🛠️ Support",
            color=discord.Color.purple(),
            permissions=discord.Permissions(
                manage_messages=True,
                kick_members=True,
                mute_members=True,
                move_members=True,
                manage_channels=False
            )
        )
        await asyncio.sleep(0.3)
        
        # Cargo Admin
        roles['admin'] = await guild.create_role(
            name="⚡ Admin",
            color=discord.Color.red(),
            permissions=discord.Permissions(
                administrator=True
            )
        )
        await asyncio.sleep(0.3)
        
        return roles

    async def build_server(self, guild, roles):
        welcome_channel = None

        # === CATEGORIA VERIFICAÇÃO (se auto_role ativo) ===
        if self.config.auto_role:
            cat_verificacao = await guild.create_category("📋 VERIFICAÇÃO")
            
            overwrites_verif = {
                guild.default_role: discord.PermissionOverwrite(view_channel=False)
            }
            
            if roles.get('nao_verificado'):
                overwrites_verif[roles['nao_verificado']] = discord.PermissionOverwrite(
                    view_channel=True,
                    send_messages=False,
                    add_reactions=False
                )
            
            await cat_verificacao.edit(overwrites=overwrites_verif)
            
            verificacao_channel = await cat_verificacao.create_text_channel("✅-verificação")
            
            # Enviar mensagem de verificação
            embed = discord.Embed(
                title="🔐 Verificação Necessária",
                description="**Bem-vindo(a)!**\n\nPara ter acesso ao servidor, reaja com ✅ abaixo!\n\nApós reagir, você terá acesso a todos os canais.",
                color=discord.Color.blue()
            )
            embed.set_footer(text="Clique no ✅ para se verificar")
            msg = await verificacao_channel.send(embed=embed)
            await msg.add_reaction("✅")
            
            await asyncio.sleep(0.5)

        # === CATEGORIA INFORMAÇÕES ===
        cat_info = await guild.create_category("📢 INFORMAÇÕES")
        
        overwrites_info = {
            guild.default_role: discord.PermissionOverwrite(
                send_messages=False,
                view_channel=True
            )
        }
        
        if self.config.smart_roles and roles.get('nao_verificado'):
            overwrites_info[roles['nao_verificado']] = discord.PermissionOverwrite(view_channel=False)
        
        if roles.get('admin'):
            overwrites_info[roles['admin']] = discord.PermissionOverwrite(
                send_messages=True,
                manage_messages=True
            )
        
        await cat_info.edit(overwrites=overwrites_info)
        
        regras = await cat_info.create_text_channel("📜-regras")
        welcome_channel = await cat_info.create_text_channel("👋-bem-vindo")
        await cat_info.create_text_channel("📣-anúncios")
        
        await asyncio.sleep(0.5)

        # === CATEGORIAS BASEADAS NAS ESCOLHAS ===
        if "games" in self.config.categories:
            await self.create_games_category(guild, roles)
            await asyncio.sleep(0.5)
        
        if "vendas" in self.config.categories:
            await self.create_vendas_category(guild, roles)
            await asyncio.sleep(0.5)
        
        if "conversas" in self.config.categories:
            await self.create_conversas_category(guild, roles)
            await asyncio.sleep(0.5)
        
        if "divulgacao" in self.config.categories:
            await self.create_divulgacao_category(guild, roles)
            await asyncio.sleep(0.5)

        # === CATEGORIA MÍDIAS ===
        cat_midia = await guild.create_category("🖼️ MÍDIAS")
        
        overwrites_midia = {
            guild.default_role: discord.PermissionOverwrite(
                send_messages=False,
                attach_files=True,
                embed_links=True,
                view_channel=True
            )
        }
        
        if self.config.smart_roles and roles.get('nao_verificado'):
            overwrites_midia[roles['nao_verificado']] = discord.PermissionOverwrite(view_channel=False)
        
        if roles.get('membro'):
            overwrites_midia[roles['membro']] = discord.PermissionOverwrite(
                send_messages=True,
                attach_files=True,
                embed_links=True
            )
        
        await cat_midia.edit(overwrites=overwrites_midia)
        await cat_midia.create_text_channel("📸-fotos")
        await cat_midia.create_text_channel("🎥-vídeos")
        await cat_midia.create_text_channel("🎨-artes")
        
        await asyncio.sleep(0.5)

        # === CATEGORIA STAFF (se tiver cargos) ===
        if self.config.smart_roles:
            cat_staff = await guild.create_category("👑 STAFF")
            
            overwrites_staff = {
                guild.default_role: discord.PermissionOverwrite(view_channel=False)
            }
            
            if roles.get('admin'):
                overwrites_staff[roles['admin']] = discord.PermissionOverwrite(view_channel=True)
            if roles.get('support'):
                overwrites_staff[roles['support']] = discord.PermissionOverwrite(view_channel=True)
            
            await cat_staff.edit(overwrites=overwrites_staff)
            await cat_staff.create_text_channel("💼-staff-chat")
            await cat_staff.create_text_channel("📊-logs")
            
            await asyncio.sleep(0.5)

        return welcome_channel

    async def create_games_category(self, guild, roles):
        cat_games = await guild.create_category("🎮 GAMES")
        
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True
            )
        }
        
        if self.config.smart_roles and roles.get('nao_verificado'):
            overwrites[roles['nao_verificado']] = discord.PermissionOverwrite(view_channel=False)
        
        await cat_games.edit(overwrites=overwrites)
        
        await cat_games.create_text_channel("💬-chat-geral")
        await cat_games.create_text_channel("🎯-procurando-time")
        await cat_games.create_text_channel("🏆-conquistas")
        await cat_games.create_voice_channel("🎮 Gaming 1")
        await cat_games.create_voice_channel("🎮 Gaming 2")
        await cat_games.create_voice_channel("🎮 AFK")

    async def create_vendas_category(self, guild, roles):
        cat_vendas = await guild.create_category("💰 VENDAS")
        
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=False
            )
        }
        
        if self.config.smart_roles and roles.get('nao_verificado'):
            overwrites[roles['nao_verificado']] = discord.PermissionOverwrite(view_channel=False)
        
        if roles.get('vendedor'):
            overwrites[roles['vendedor']] = discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True
            )
        
        if roles.get('comprador'):
            overwrites[roles['comprador']] = discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True
            )
        
        await cat_vendas.edit(overwrites=overwrites)
        
        await cat_vendas.create_text_channel("🛍️-produtos")
        await cat_vendas.create_text_channel("⭐-avaliações")
        await cat_vendas.create_text_channel("💳-pagamentos-info")
        await cat_vendas.create_text_channel("🎫-abrir-ticket")

    async def create_conversas_category(self, guild, roles):
        cat_conversas = await guild.create_category("💬 CONVERSAS")
        
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True
            )
        }
        
        if self.config.smart_roles and roles.get('nao_verificado'):
            overwrites[roles['nao_verificado']] = discord.PermissionOverwrite(view_channel=False)
        
        await cat_conversas.edit(overwrites=overwrites)
        
        await cat_conversas.create_text_channel("💭-chat-geral")
        await cat_conversas.create_text_channel("🎭-off-topic")
        await cat_conversas.create_text_channel("😂-memes")
        await cat_conversas.create_text_channel("❓-dúvidas")
        await cat_conversas.create_voice_channel("🔊 Voz Geral")
        await cat_conversas.create_voice_channel("🎵 Música")

    async def create_divulgacao_category(self, guild, roles):
        cat_divulgacao = await guild.create_category("📢 DIVULGAÇÃO")
        
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True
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
        await interaction.response.send_message("❌ Você precisa ser **Administrador** para usar este comando!", ephemeral=True)
        return

    config = ServerConfig()
    
    embed = discord.Embed(
        title="🎨 Configuração Inteligente do Servidor",
        description="**De que tipo você quer seu servidor?**\n\nSelecione uma ou mais categorias abaixo.\nVocê pode escolher múltiplas opções!\n\n🎮 **Games/Jogos** - Para comunidades de jogos\n💰 **Vendas** - Para vender produtos/serviços\n💬 **Conversas** - Para bate-papo geral\n📢 **Divulgação** - Para divulgar conteúdo",
        color=discord.Color.blue()
    )
    embed.set_footer(text="Clique nas opções desejadas e depois em Enviar")
    
    view = CategoryView(config)
    await interaction.response.send_message(embed=embed, view=view)

# Sistema de Auto Role (reagir à mensagem)
@bot.event
async def on_raw_reaction_add(payload):
    if payload.member.bot:
        return
    
    guild = bot.get_guild(payload.guild_id)
    if not guild:
        return
        
    channel = guild.get_channel(payload.channel_id)
    if not channel:
        return
    
    # Verificar se é no canal de verificação
    if channel.name == "✅-verificação" and str(payload.emoji) == "✅":
        # Buscar cargos
        nao_verificado = discord.utils.get(guild.roles, name="🔒 Não Verificado")
        membro_role = discord.utils.get(guild.roles, name="✅ Membro")
        
        if nao_verificado and membro_role and payload.member:
            try:
                await payload.member.remove_roles(nao_verificado)
                await payload.member.add_roles(membro_role)
                
                # Enviar DM de boas-vindas
                try:
                    embed = discord.Embed(
                        title="✅ Verificado com Sucesso!",
                        description=f"**Bem-vindo(a) ao {guild.name}!**\n\nVocê agora tem acesso completo ao servidor.\nDivirta-se! 🎉",
                        color=discord.Color.green()
                    )
                    embed.set_thumbnail(url=guild.icon.url if guild.icon else None)
                    await payload.member.send(embed=embed)
                except:
                    pass
                
                # Remover reação do usuário
                message = await channel.fetch_message(payload.message_id)
                await message.remove_reaction(payload.emoji, payload.member)
                
            except Exception as e:
                print(f"Erro ao verificar membro: {e}")

# Evento de novo membro (adicionar cargo não verificado)
@bot.event
async def on_member_join(member):
    nao_verificado = discord.utils.get(member.guild.roles, name="🔒 Não Verificado")
    if nao_verificado:
        try:
            await member.add_roles(nao_verificado)
        except Exception as e:
            print(f"Erro ao adicionar cargo: {e}")

@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync()
        print(f'✅ Bot online como {bot.user}')
        print(f'🔗 Em {len(bot.guilds)} servidor(es)')
        print(f'⚡ {len(synced)} comando(s) sincronizado(s)')
    except Exception as e:
        print(f'Erro ao sincronizar: {e}')

# Iniciar o bot
if __name__ == "__main__":
    keep_alive()  # Sistema de keep-alive
    
    # Pegar token do ambiente
    TOKEN = os.getenv('DISCORD_TOKEN')
    
    if not TOKEN:
        print("❌ ERRO: Token não encontrado!")
        print("📝 Crie um Secret chamado DISCORD_TOKEN")
    else:
        print("🚀 Iniciando bot...")
        try:
            bot.run(TOKEN)
        except Exception as e:
            print(f"❌ Erro ao iniciar: {e}")