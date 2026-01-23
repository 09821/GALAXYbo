import discord
from discord.ext import commands
from discord import app_commands
import os
from flask import Flask
from threading import Thread

# Configuração do bot
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# Flask para manter o bot online (keep-alive)
app = Flask('')

@app.route('/')
def home():
    return "Bot está online!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# Views para os menus interativos
class CategorySelect(discord.ui.View):
    def __init__(self, language):
        super().__init__(timeout=300)
        self.language = language
        self.selected_categories = []
        
        # Textos em diferentes idiomas
        self.texts = {
            "pt": {
                "games": "🎮 Games/Jogos",
                "sales": "💰 Vendas",
                "chat": "💬 Conversas",
                "promo": "📢 Divulgação",
                "submit": "Enviar",
                "select": "Selecione as categorias do servidor:"
            },
            "en": {
                "games": "🎮 Games",
                "sales": "💰 Sales",
                "chat": "💬 Chat",
                "promo": "📢 Promotion",
                "submit": "Submit",
                "select": "Select server categories:"
            },
            "es": {
                "games": "🎮 Juegos",
                "sales": "💰 Ventas",
                "chat": "💬 Conversaciones",
                "promo": "📢 Promoción",
                "submit": "Enviar",
                "select": "Selecciona las categorías del servidor:"
            }
        }
    
    @discord.ui.button(label="🎮 Games/Jogos", style=discord.ButtonStyle.secondary, custom_id="games")
    async def games_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if "games" in self.selected_categories:
            self.selected_categories.remove("games")
            button.style = discord.ButtonStyle.secondary
        else:
            self.selected_categories.append("games")
            button.style = discord.ButtonStyle.success
        await interaction.response.edit_message(view=self)
    
    @discord.ui.button(label="💰 Vendas", style=discord.ButtonStyle.secondary, custom_id="sales")
    async def sales_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if "sales" in self.selected_categories:
            self.selected_categories.remove("sales")
            button.style = discord.ButtonStyle.secondary
        else:
            self.selected_categories.append("sales")
            button.style = discord.ButtonStyle.success
        await interaction.response.edit_message(view=self)
    
    @discord.ui.button(label="💬 Conversas", style=discord.ButtonStyle.secondary, custom_id="chat")
    async def chat_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if "chat" in self.selected_categories:
            self.selected_categories.remove("chat")
            button.style = discord.ButtonStyle.secondary
        else:
            self.selected_categories.append("chat")
            button.style = discord.ButtonStyle.success
        await interaction.response.edit_message(view=self)
    
    @discord.ui.button(label="📢 Divulgação", style=discord.ButtonStyle.secondary, custom_id="promo")
    async def promo_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if "promo" in self.selected_categories:
            self.selected_categories.remove("promo")
            button.style = discord.ButtonStyle.secondary
        else:
            self.selected_categories.append("promo")
            button.style = discord.ButtonStyle.success
        await interaction.response.edit_message(view=self)
    
    @discord.ui.button(label="✅ Enviar", style=discord.ButtonStyle.primary, custom_id="submit", row=1)
    async def submit_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.selected_categories:
            await interaction.response.send_message("❌ Por favor, selecione pelo menos uma categoria!", ephemeral=True)
            return
        
        # Avançar para a próxima etapa
        view = RolesSelect(self.language, self.selected_categories)
        embed = discord.Embed(
            title="⚙️ Configuração de Cargos",
            description="Quer criação de cargos inteligentes?",
            color=discord.Color.blue()
        )
        await interaction.response.edit_message(embed=embed, view=view)

class RolesSelect(discord.ui.View):
    def __init__(self, language, categories):
        super().__init__(timeout=300)
        self.language = language
        self.categories = categories
        self.create_roles = None
    
    @discord.ui.button(label="✅ Sim", style=discord.ButtonStyle.success, custom_id="yes_roles")
    async def yes_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.create_roles = True
        view = AutoRoleSelect(self.language, self.categories, self.create_roles)
        embed = discord.Embed(
            title="🎭 Sistema de Auto Role",
            description="Quer sistema inteligente de Auto Role?",
            color=discord.Color.blue()
        )
        await interaction.response.edit_message(embed=embed, view=view)
    
    @discord.ui.button(label="❌ Não", style=discord.ButtonStyle.danger, custom_id="no_roles")
    async def no_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.create_roles = False
        view = AutoRoleSelect(self.language, self.categories, self.create_roles)
        embed = discord.Embed(
            title="🎭 Sistema de Auto Role",
            description="Quer sistema inteligente de Auto Role?",
            color=discord.Color.blue()
        )
        await interaction.response.edit_message(embed=embed, view=view)

class AutoRoleSelect(discord.ui.View):
    def __init__(self, language, categories, create_roles):
        super().__init__(timeout=300)
        self.language = language
        self.categories = categories
        self.create_roles = create_roles
        self.auto_role = None
    
    @discord.ui.button(label="✅ Sim", style=discord.ButtonStyle.success, custom_id="yes_autorole")
    async def yes_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.auto_role = True
        await interaction.response.edit_message(content="⏳ Configurando seu servidor... Isso pode levar alguns segundos.", embed=None, view=None)
        await self.create_server_structure(interaction)
    
    @discord.ui.button(label="❌ Não", style=discord.ButtonStyle.danger, custom_id="no_autorole")
    async def no_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.auto_role = False
        await interaction.response.edit_message(content="⏳ Configurando seu servidor... Isso pode levar alguns segundos.", embed=None, view=None)
        await self.create_server_structure(interaction)
    
    async def create_server_structure(self, interaction: discord.Interaction):
        guild = interaction.guild
        
        try:
            # Criar cargos se solicitado
            roles_created = {}
            if self.create_roles:
                # Cargo de Dono
                role_owner = await guild.create_role(
                    name="👑 Dono",
                    color=discord.Color.gold(),
                    permissions=discord.Permissions.all()
                )
                roles_created["owner"] = role_owner
                
                # Cargo de Admin
                role_admin = await guild.create_role(
                    name="⚔️ Admin",
                    color=discord.Color.red(),
                    permissions=discord.Permissions(administrator=True)
                )
                roles_created["admin"] = role_admin
                
                # Cargo de Support
                role_support = await guild.create_role(
                    name="🛠️ Support",
                    color=discord.Color.blue(),
                    permissions=discord.Permissions(
                        manage_messages=True,
                        kick_members=True,
                        ban_members=False
                    )
                )
                roles_created["support"] = role_support
                
                # Cargo de Membro Verificado
                role_verified = await guild.create_role(
                    name="✅ Membro Verificado",
                    color=discord.Color.green()
                )
                roles_created["verified"] = role_verified
                
                # Cargo de Não Verificado
                role_unverified = await guild.create_role(
                    name="❌ Não Verificado",
                    color=discord.Color.greyple()
                )
                roles_created["unverified"] = role_unverified
                
                # Cargos especiais para vendas
                if "sales" in self.categories:
                    role_seller = await guild.create_role(
                        name="💼 Vendedor",
                        color=discord.Color.purple()
                    )
                    roles_created["seller"] = role_seller
                    
                    role_buyer = await guild.create_role(
                        name="🛒 Comprador",
                        color=discord.Color.teal()
                    )
                    roles_created["buyer"] = role_buyer
            
            # Categoria para verificação (se auto_role ativado)
            if self.auto_role:
                category_verification = await guild.create_category("🔒 VERIFICAÇÃO")
                
                # Configurar permissões para não verificados verem apenas esse canal
                overwrites_verification = {
                    guild.default_role: discord.PermissionOverwrite(read_messages=False),
                    guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
                }
                
                if self.create_roles and "unverified" in roles_created:
                    overwrites_verification[roles_created["unverified"]] = discord.PermissionOverwrite(
                        read_messages=True,
                        send_messages=False,
                        add_reactions=True
                    )
                
                channel_verification = await guild.create_text_channel(
                    "verificação",
                    category=category_verification,
                    overwrites=overwrites_verification
                )
                
                # Enviar mensagem de verificação
                embed_verify = discord.Embed(
                    title="🎉 Bem-vindo ao servidor!",
                    description="Reaja com ✅ para se verificar e ter acesso aos canais!",
                    color=discord.Color.green()
                )
                message = await channel_verification.send(embed=embed_verify)
                await message.add_reaction("✅")
                
                # Salvar ID da mensagem para o evento on_reaction_add
                bot.verification_messages[message.id] = {
                    "guild_id": guild.id,
                    "unverified_role": roles_created.get("unverified"),
                    "verified_role": roles_created.get("verified")
                }
            
            # Categoria INFORMAÇÕES (sempre criar)
            category_info = await guild.create_category("📋 INFORMAÇÕES")
            
            overwrites_info = {
                guild.default_role: discord.PermissionOverwrite(
                    read_messages=True,
                    send_messages=False
                ),
                guild.me: discord.PermissionOverwrite(
                    read_messages=True,
                    send_messages=True
                )
            }
            
            if self.create_roles and "admin" in roles_created:
                overwrites_info[roles_created["admin"]] = discord.PermissionOverwrite(
                    read_messages=True,
                    send_messages=True
                )
            
            await guild.create_text_channel("regras", category=category_info, overwrites=overwrites_info)
            await guild.create_text_channel("anúncios", category=category_info, overwrites=overwrites_info)
            
            # Categoria CHAT GERAL (única para textos)
            category_chat = await guild.create_category("💬 CHAT GERAL")
            
            overwrites_chat = {
                guild.default_role: discord.PermissionOverwrite(read_messages=True, send_messages=True),
                guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
            }
            
            if self.auto_role and self.create_roles and "unverified" in roles_created:
                overwrites_chat[roles_created["unverified"]] = discord.PermissionOverwrite(read_messages=False)
            
            # Canal de bate-papo geral (único)
            await guild.create_text_channel("bate-papo-geral", category=category_chat, overwrites=overwrites_chat)
            
            # Canal de mídias
            overwrites_media = overwrites_chat.copy()
            await guild.create_text_channel("mídias", category=category_chat, overwrites=overwrites_media)
            
            # Canais específicos baseados nas categorias
            if "games" in self.categories:
                await guild.create_text_channel("games", category=category_chat, overwrites=overwrites_chat)
            
            if "sales" in self.categories:
                await guild.create_text_channel("vendas", category=category_chat, overwrites=overwrites_chat)
                await guild.create_text_channel("avaliações", category=category_chat, overwrites=overwrites_chat)
            
            if "promo" in self.categories:
                await guild.create_text_channel("divulgação", category=category_chat, overwrites=overwrites_chat)
            
            # Categoria VOZ (única para todos os canais de voz)
            category_voice = await guild.create_category("🔊 CANAIS DE VOZ")
            
            overwrites_voice = {
                guild.default_role: discord.PermissionOverwrite(connect=True, speak=True),
                guild.me: discord.PermissionOverwrite(connect=True, speak=True)
            }
            
            if self.auto_role and self.create_roles and "unverified" in roles_created:
                overwrites_voice[roles_created["unverified"]] = discord.PermissionOverwrite(connect=False)
            
            # Canais de voz baseados nas categorias
            await guild.create_voice_channel("Sala Geral", category=category_voice, overwrites=overwrites_voice)
            
            if "games" in self.categories:
                await guild.create_voice_channel("Games", category=category_voice, overwrites=overwrites_voice)
            
            if "sales" in self.categories:
                await guild.create_voice_channel("Atendimento", category=category_voice, overwrites=overwrites_voice)
            
            # Categoria STAFF (se criar cargos)
            if self.create_roles:
                category_staff = await guild.create_category("👥 STAFF")
                
                overwrites_staff = {
                    guild.default_role: discord.PermissionOverwrite(read_messages=False),
                    guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
                }
                
                if "admin" in roles_created:
                    overwrites_staff[roles_created["admin"]] = discord.PermissionOverwrite(
                        read_messages=True,
                        send_messages=True
                    )
                if "support" in roles_created:
                    overwrites_staff[roles_created["support"]] = discord.PermissionOverwrite(
                        read_messages=True,
                        send_messages=True
                    )
                
                await guild.create_text_channel("staff-chat", category=category_staff, overwrites=overwrites_staff)
            
            # Mensagem de sucesso
            embed_success = discord.Embed(
                title="✅ Servidor Configurado com Sucesso!",
                description=f"Seu servidor foi configurado com as seguintes opções:\n\n"
                           f"**Categorias:** {', '.join(self.categories)}\n"
                           f"**Cargos Inteligentes:** {'Sim' if self.create_roles else 'Não'}\n"
                           f"**Auto Role:** {'Sim' if self.auto_role else 'Não'}",
                color=discord.Color.green()
            )
            await interaction.followup.send(embed=embed_success)
            
        except Exception as e:
            await interaction.followup.send(f"❌ Erro ao configurar o servidor: {str(e)}")

# Seletor de idioma
class LanguageSelect(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)
        self.language = None
    
    @discord.ui.button(label="🇧🇷 Português", style=discord.ButtonStyle.primary, custom_id="pt")
    async def pt_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.language = "pt"
        view = CategorySelect(self.language)
        embed = discord.Embed(
            title="🎯 Escolha as Categorias do Servidor",
            description="Selecione uma ou mais categorias para o seu servidor.\nClique em **Enviar** quando terminar.",
            color=discord.Color.blue()
        )
        await interaction.response.edit_message(embed=embed, view=view)
    
    @discord.ui.button(label="🇺🇸 English", style=discord.ButtonStyle.primary, custom_id="en")
    async def en_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.language = "en"
        view = CategorySelect(self.language)
        embed = discord.Embed(
            title="🎯 Choose Server Categories",
            description="Select one or more categories for your server.\nClick **Submit** when done.",
            color=discord.Color.blue()
        )
        await interaction.response.edit_message(embed=embed, view=view)
    
    @discord.ui.button(label="🇪🇸 Español", style=discord.ButtonStyle.primary, custom_id="es")
    async def es_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.language = "es"
        view = CategorySelect(self.language)
        embed = discord.Embed(
            title="🎯 Elige las Categorías del Servidor",
            description="Selecciona una o más categorías para tu servidor.\nHaz clic en **Enviar** cuando termines.",
            color=discord.Color.blue()
        )
        await interaction.response.edit_message(embed=embed, view=view)

# Comando /configure
@bot.tree.command(name="configure", description="Configure seu servidor automaticamente")
async def configure(interaction: discord.Interaction):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ Você precisa ser administrador para usar este comando!", ephemeral=True)
        return
    
    view = LanguageSelect()
    embed = discord.Embed(
        title="🌍 Escolha o Idioma / Choose Language / Elige el Idioma",
        description="Selecione o idioma para configuração do servidor",
        color=discord.Color.blue()
    )
    await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

# Evento de verificação por reação
bot.verification_messages = {}

@bot.event
async def on_raw_reaction_add(payload):
    if payload.user_id == bot.user.id:
        return
    
    if payload.message_id in bot.verification_messages:
        data = bot.verification_messages[payload.message_id]
        guild = bot.get_guild(data["guild_id"])
        member = guild.get_member(payload.user_id)
        
        if str(payload.emoji) == "✅":
            # Remover cargo não verificado e adicionar verificado
            if data["unverified_role"]:
                await member.remove_roles(data["unverified_role"])
            if data["verified_role"]:
                await member.add_roles(data["verified_role"])

# Evento quando um membro entra
@bot.event
async def on_member_join(member):
    guild = member.guild
    
    # Procurar por cargo "Não Verificado"
    unverified_role = discord.utils.get(guild.roles, name="❌ Não Verificado")
    
    if unverified_role:
        await member.add_roles(unverified_role)

# Evento quando o bot está pronto
@bot.event
async def on_ready():
    print(f'✅ Bot conectado como {bot.user}')
    print(f'📊 Conectado a {len(bot.guilds)} servidor(es)')
    
    try:
        synced = await bot.tree.sync()
        print(f'✅ {len(synced)} comando(s) sincronizado(s)')
    except Exception as e:
        print(f'❌ Erro ao sincronizar comandos: {e}')

# Iniciar keep-alive e bot
if __name__ == "__main__":
    keep_alive()
    
    # Pegar token do ambiente (Secrets)
    TOKEN = os.environ.get('DISCORD_TOKEN')
    
    if not TOKEN:
        print("❌ ERRO: Token do Discord não encontrado!")
        print("Configure a variável DISCORD_TOKEN nos Secrets")
    else:
        bot.run(TOKEN)