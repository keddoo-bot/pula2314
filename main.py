import asyncio
import io
import json
import os
import random
import re
import secrets
import sys
import time

import discord

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BOT_TOKEN = os.environ.get("DISCORD_TOKEN", "").strip()
if not BOT_TOKEN:
    _token_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "token.txt")
    if os.path.exists(_token_file):
        with open(_token_file, "r", encoding="utf-8") as _f:
            BOT_TOKEN = _f.read().strip()
GUILD_ID = int(os.environ.get("GUILD_ID", "1585157440553619480"))

ROLES = [
    ("Member", discord.Color.from_rgb(149, 165, 166), discord.Permissions.none(), True),
    ("Client", discord.Color.from_rgb(52, 152, 219), discord.Permissions.none(), True),
    ("Support", discord.Color.from_rgb(46, 204, 113), discord.Permissions(
        send_messages=True, read_message_history=True, attach_files=True, embed_links=True), True),
    ("Moderator", discord.Color.from_rgb(155, 89, 182), discord.Permissions(
        kick_members=True, manage_messages=True, moderate_members=True, view_audit_log=True), True),
    ("Admin", discord.Color.from_rgb(230, 126, 34), discord.Permissions(
        manage_channels=True, manage_roles=True, manage_messages=True, manage_webhooks=True,
        kick_members=True, ban_members=True, moderate_members=True,
        view_audit_log=True, manage_nicknames=True), True),
    ("Owner", discord.Color.from_rgb(231, 76, 60), discord.Permissions(administrator=True), True),
]

# Customer roles: granted by staff from tickets or the staff role panel.
LIFETIME_ROLE_NAME = "Lifetime User"
PURCHASE_ROLES = [
    ("Lifetime User", discord.Color.from_rgb(87, 242, 135)),
    ("Steam-Gen-User", discord.Color.from_rgb(59, 130, 246)),
    ("Steam-NFA-User", discord.Color.from_rgb(96, 165, 250)),
    ("HWID-Spoofer-User", discord.Color.from_rgb(46, 204, 113)),
    ("Reported-HWID-Spoofer-User", discord.Color.from_rgb(34, 197, 94)),
    ("ROBRUN-External-User", discord.Color.from_rgb(249, 115, 22)),
    ("ROBRUN-Internal-User", discord.Color.from_rgb(251, 146, 60)),
    ("Fortnite-External-User", discord.Color.from_rgb(168, 85, 247)),
    ("Rust-External-User", discord.Color.from_rgb(239, 68, 68)),
    ("Rust-Internal-User", discord.Color.from_rgb(220, 38, 38)),
]
PURCHASE_ROLE_NAMES = [name for name, _ in PURCHASE_ROLES]
POSITIONS = {"Owner": 16, "Admin": 15, "Moderator": 14, "Support": 13,
             "Client": 12, "Member": 11}
for _pos, (_role_name, _role_color) in enumerate(reversed(PURCHASE_ROLES), start=1):
    POSITIONS[_role_name] = _pos
STAFF_ROLES = ["Owner", "Admin", "Moderator", "Support"]
TICKET_CATEGORY = "🎫 TICKETS"
TICKET_PANEL_CHANNEL = "🎫・open-ticket"
PANEL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ticket_panel.json")
VERIFY_CATEGORY = "✅ VERIFICATION"
VERIFY_CHANNEL = "✅・verify"
VERIFY_PANEL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "verify_panel.json")
CONTENT_ROLES = ["Member", "Client", "Support", "Moderator", "Admin", "Owner"]
READONLY_ROLES = ["Member", "Client"]
VOUCH_CHANNEL = "⭐・vouches"
VOUCH_CHANNEL_ID = 1585162258219143188
VOUCH_PANEL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vouch_panel.json")
PRODUCTS_CHANNEL = "📦・products"
PRODUCTS_PANEL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "products_panel.json")
STORE_URL = "https://keddooplm.netlify.app"
ROLE_PANEL_CHANNEL = "📋・claimed-orders"
ROLE_PANEL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "role_panel.json")
GIVEAWAY_CHANNEL = "🎁・giveaways"
GIVEAWAY_CHANNEL_ID = 0
GIVEAWAY_PANEL_CHANNEL = "🎁・giveaway-panel"
GIVEAWAY_PANEL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "giveaway_control_panel.json")
GIVEAWAY_TEASER_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "giveaway_teaser.json")
GIVEAWAY_TEASER = ("When we reach 100 members, I'll kick off the giveaway "
                   "with 5 free keys for Internal Rob Run")
GIVEAWAY_STATE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "giveaways.json")
GIVEAWAYS = {}
GIVEAWAY_TASKS = {}
_giveaways_restored = False

CATEGORY_ALIASES = {
    "✅ VERIFICATION": ["✅ VERIFICARE"],
    "🎫 SUPPORT": ["🎫 SUPORT"],
    "💬 COMMUNITY": ["💬 COMUNITATE"],
}
CHANNEL_ALIASES = {
    "✅・verify": ["✅・verifica"],
    "📢・announcements": ["📢・anunturi"],
    "📜・rules": ["📜・regulament"],
    "📦・products": ["📦・produse"],
    "🎫・open-ticket": ["🎫・deschide-ticket"],
    "📋・claimed-orders": ["📋・comenzi-preluate"],
}

PUBLIC_STRUCTURE = [
    ("📢 INFO", [
        ("📢・announcements", "readonly"),
        ("📜・rules", "readonly"),
        ("🎁・giveaways", "react"),
    ]),
    ("🛒 SHOP", [
        ("📦・products", "readonly"),
        ("⭐・vouches", "react"),
    ]),
    ("🎫 SUPPORT", [
        ("🎫・open-ticket", "readonly"),
    ]),
    ("💬 COMMUNITY", [
        ("💬・general", "open"),
    ]),
]

STAFF_CATEGORY = ("🔒 STAFF", [
    "💼・staff-chat",
    "📋・claimed-orders",
    "📁・logs",
    "🎁・giveaway-panel",
])

RULES_CHANNEL = "📜・rules"
RULES_PANEL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rules_panel.json")
VOICE_CATEGORY = ("🔊 VOICE", [
    "🔊・Room 1",
    "🔊・Room 2",
    "🔊・Room 3",
    "🔊・Room 4",
    "🔊・Room 5",
])

client = discord.Client(intents=discord.Intents.default())
_ready_done = False
_health_task = None


def get_public_url():
    for key in ("PUBLIC_URL", "RENDER_EXTERNAL_URL"):
        value = os.environ.get(key, "").strip()
        if value.startswith(("http://", "https://")):
            return value.rstrip("/")
    host = os.environ.get("RENDER_EXTERNAL_HOSTNAME", "").strip()
    if host:
        return "https://" + host.rstrip("/")
    return ""


async def start_health_server():
    port = int(os.environ.get("PORT", "0") or 0)
    if port <= 0:
        return
    import aiohttp
    from aiohttp import web

    base_dir = os.path.dirname(os.path.abspath(__file__))
    verify_page_path = os.path.join(base_dir, "verify.html")
    icon_path = os.path.join(base_dir, "server_icon.png")
    no_store = {"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"}

    try:
        with open(icon_path, "rb") as f:
            icon_bytes = f.read()
    except OSError:
        icon_bytes = b""

    async def handle(request):
        return web.Response(text="keddoo.plm bot online", status=200)

    async def serve_icon(request):
        if not icon_bytes:
            return web.Response(status=404, text="Not found")
        return web.Response(
            body=icon_bytes,
            content_type="image/png",
            headers={"Cache-Control": "public, max-age=3600", "X-Content-Type-Options": "nosniff"},
        )

    async def serve_verify_page(request):
        try:
            with open(verify_page_path, "r", encoding="utf-8") as f:
                body = f.read()
        except OSError:
            return web.Response(status=404, text="Verification page not found.")
        return web.Response(
            text=body, content_type="text/html", charset="utf-8", headers=no_store)

    async def api_verify(request):
        auth = request.headers.get("Authorization", "")
        if not auth.lower().startswith("bearer "):
            return web.json_response(
                {"ok": False, "error": "Missing Discord access token."},
                status=401, headers=no_store)
        token = auth[7:].strip()
        if not token or len(token) > 512:
            return web.json_response(
                {"ok": False, "error": "Invalid Discord access token."},
                status=401, headers=no_store)

        guild = client.get_guild(GUILD_ID)
        if guild is None:
            return web.json_response(
                {"ok": False, "error": "The bot is still starting. Please try again in a few seconds."},
                status=503, headers=no_store)

        try:
            timeout = aiohttp.ClientTimeout(total=15)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(
                        "https://discord.com/api/v10/users/@me",
                        headers={
                            "Authorization": f"Bearer {token}",
                            "User-Agent": "DiscordBot (keddoo-verify, 1.0)",
                        }) as resp:
                    if resp.status != 200:
                        return web.json_response(
                            {"ok": False, "error": "Your Discord login expired or is invalid. Please try again."},
                            status=401, headers=no_store)
                    user = await resp.json()
        except Exception:
            return web.json_response(
                {"ok": False, "error": "Could not reach Discord right now. Please try again."},
                status=502, headers=no_store)

        uid_raw = str(user.get("id", ""))
        if not uid_raw.isdigit():
            return web.json_response(
                {"ok": False, "error": "Invalid Discord account data."},
                status=400, headers=no_store)
        uid = int(uid_raw)

        member = guild.get_member(uid)
        if member is None:
            try:
                member = await guild.fetch_member(uid)
            except discord.NotFound:
                return web.json_response(
                    {"ok": False, "error": "You are not a member of this Discord server. Join the server first, then verify."},
                    status=403, headers=no_store)
            except discord.HTTPException:
                return web.json_response(
                    {"ok": False, "error": "Could not load your server profile. Please try again."},
                    status=502, headers=no_store)

        member_role = discord.utils.get(guild.roles, name="Member")
        if member_role is None:
            return web.json_response(
                {"ok": False, "error": "The Member role is missing. Please contact an admin."},
                status=500, headers=no_store)

        already = member_role in member.roles
        if not already:
            try:
                await member.add_roles(member_role, reason="Verification via website")
            except discord.Forbidden:
                return web.json_response(
                    {"ok": False, "error": "The bot does not have permission to assign the Member role."},
                    status=500, headers=no_store)
            except discord.HTTPException:
                return web.json_response(
                    {"ok": False, "error": "Could not assign the Member role. Please try again."},
                    status=500, headers=no_store)

        display_name = user.get("global_name") or user.get("username") or "there"
        state_note = "already verified" if already else "verified"
        print(f"[+] website verification: {display_name} ({uid}) {state_note}")
        return web.json_response(
            {"ok": True, "already": already, "username": display_name},
            status=200, headers=no_store)

    app = web.Application()
    app.router.add_get("/", handle)
    app.router.add_get("/health", handle)
    app.router.add_get("/verify", serve_verify_page)
    app.router.add_get("/verify/", serve_verify_page)
    app.router.add_get("/assets/server-icon.png", serve_icon)
    app.router.add_get("/favicon.ico", serve_icon)
    app.router.add_post("/api/verify", api_verify)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    print(f"[+] web server listening on port {port} (health + /verify)")


def has_staff(member):
    perms = getattr(member, "guild_permissions", None)
    if perms is not None and perms.administrator:
        return True
    return any(role.name in STAFF_ROLES for role in getattr(member, "roles", []))


def parse_topic(topic):
    if not topic or not topic.startswith("ticket:"):
        return None, None
    uid = topic.split("|")[0].split(":", 1)[1]
    claimed = None
    for part in topic.split("|")[1:]:
        if part.startswith("claimed:"):
            claimed = part.split(":", 1)[1]
    return uid, claimed


def get_vouch_channel(guild):
    ch = discord.utils.get(guild.text_channels, name=VOUCH_CHANNEL)
    if ch is None:
        ch = guild.get_channel(VOUCH_CHANNEL_ID)
    return ch if isinstance(ch, discord.TextChannel) else None


def get_giveaway_channel(guild):
    ch = discord.utils.get(guild.text_channels, name=GIVEAWAY_CHANNEL)
    if ch is None and GIVEAWAY_CHANNEL_ID:
        ch = guild.get_channel(GIVEAWAY_CHANNEL_ID)
    return ch if isinstance(ch, discord.TextChannel) else None


def get_giveaway_panel_channel(guild):
    ch = discord.utils.get(guild.text_channels, name=GIVEAWAY_PANEL_CHANNEL)
    return ch if isinstance(ch, discord.TextChannel) else None


def get_products_channel(guild):
    ch = discord.utils.get(guild.text_channels, name=PRODUCTS_CHANNEL)
    return ch if isinstance(ch, discord.TextChannel) else None


def get_purchase_role_options():
    return [discord.SelectOption(label=name, value=name) for name in PURCHASE_ROLE_NAMES]


async def resolve_member(guild, user_id):
    try:
        uid = int(user_id)
    except (TypeError, ValueError):
        return None
    member = guild.get_member(uid)
    if member is not None:
        return member
    try:
        return await guild.fetch_member(uid)
    except discord.HTTPException:
        return None


async def apply_purchase_roles(guild, member, role_names, add, actor=None):
    roles = []
    for name in dict.fromkeys(role_names):
        if name not in PURCHASE_ROLE_NAMES:
            continue
        role = discord.utils.get(guild.roles, name=name)
        if role is not None:
            roles.append(role)
    if not roles:
        return []
    actor_name = getattr(actor, "name", None) or "staff"
    reason = f"Purchase roles {'added' if add else 'removed'} by {actor_name}"
    if add:
        await member.add_roles(*roles, reason=reason)
    else:
        await member.remove_roles(*roles, reason=reason)
    return roles


async def finish_purchase_roles(interaction, target_id, role_names, add):
    if not has_staff(interaction.user):
        await interaction.response.send_message(
            "Only staff can manage purchase roles.", ephemeral=True)
        return
    guild = interaction.guild
    if guild is None:
        await interaction.response.send_message("This only works on a server.", ephemeral=True)
        return
    if not role_names:
        await interaction.response.send_message(
            "Select at least one role first.", ephemeral=True)
        return
    member = await resolve_member(guild, target_id)
    if member is None:
        await interaction.response.send_message(
            "That member is no longer on the server.", ephemeral=True)
        return
    try:
        applied = await apply_purchase_roles(
            guild, member, role_names, add, interaction.user)
    except discord.HTTPException:
        await interaction.response.send_message(
            "Couldn't update the roles. Make sure my role is above the customer roles "
            "in Server Settings → Roles.", ephemeral=True)
        return
    if not applied:
        await interaction.response.send_message(
            "Those roles don't exist yet. Restart the bot once so it creates them.",
            ephemeral=True)
        return
    mentions = ", ".join(r.mention for r in applied)
    if add:
        text = f"✅ Added {mentions} to {member.mention}."
    else:
        text = f"🗑️ Removed {mentions} from {member.mention}."
    await interaction.response.send_message(text, ephemeral=True)


class TicketRoleView(discord.ui.View):
    def __init__(self, target_id):
        super().__init__(timeout=300)
        self.target_id = int(target_id)
        self.selected = []
        roles = discord.ui.Select(
            placeholder="Select the role(s) this customer bought",
            min_values=1,
            max_values=len(PURCHASE_ROLE_NAMES),
            options=get_purchase_role_options(),
        )
        roles.callback = self.pick_roles
        self.add_item(roles)
        assign = discord.ui.Button(
            label="Assign Roles",
            emoji="✅",
            style=discord.ButtonStyle.success,
        )
        assign.callback = self.assign
        self.add_item(assign)
        remove = discord.ui.Button(
            label="Remove Roles",
            emoji="🗑️",
            style=discord.ButtonStyle.danger,
        )
        remove.callback = self.remove
        self.add_item(remove)

    async def pick_roles(self, interaction: discord.Interaction):
        self.selected = list((interaction.data or {}).get("values", []))
        await interaction.response.defer()

    async def assign(self, interaction: discord.Interaction):
        await finish_purchase_roles(interaction, self.target_id, self.selected, True)

    async def remove(self, interaction: discord.Interaction):
        await finish_purchase_roles(interaction, self.target_id, self.selected, False)


class RolePanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self._users = {}
        self._roles = {}
        users = discord.ui.UserSelect(
            placeholder="1. Select the member",
            min_values=1,
            max_values=1,
            custom_id="role_panel_user",
        )
        users.callback = self.pick_user
        self.add_item(users)
        roles = discord.ui.Select(
            placeholder="2. Select the purchased role(s)",
            min_values=1,
            max_values=len(PURCHASE_ROLE_NAMES),
            options=get_purchase_role_options(),
            custom_id="role_panel_roles",
        )
        roles.callback = self.pick_roles
        self.add_item(roles)
        assign = discord.ui.Button(
            label="Assign Roles",
            emoji="✅",
            style=discord.ButtonStyle.success,
            custom_id="role_panel_assign",
        )
        assign.callback = self.assign
        self.add_item(assign)
        remove = discord.ui.Button(
            label="Remove Roles",
            emoji="🗑️",
            style=discord.ButtonStyle.danger,
            custom_id="role_panel_remove",
        )
        remove.callback = self.remove
        self.add_item(remove)

    @staticmethod
    def _remember(store, key, value):
        if len(store) >= 500:
            store.clear()
        store[key] = value

    async def pick_user(self, interaction: discord.Interaction):
        if not has_staff(interaction.user):
            await interaction.response.send_message(
                "Only staff can manage purchase roles.", ephemeral=True)
            return
        values = list((interaction.data or {}).get("values", []))
        if values:
            self._remember(self._users, interaction.user.id, values[0])
        await interaction.response.defer()

    async def pick_roles(self, interaction: discord.Interaction):
        if not has_staff(interaction.user):
            await interaction.response.send_message(
                "Only staff can manage purchase roles.", ephemeral=True)
            return
        values = list((interaction.data or {}).get("values", []))
        if values:
            self._remember(self._roles, interaction.user.id, values)
        await interaction.response.defer()

    async def assign(self, interaction: discord.Interaction):
        target = self._users.get(interaction.user.id)
        roles = self._roles.get(interaction.user.id, [])
        if target is None:
            await interaction.response.send_message(
                "Select the member first.", ephemeral=True)
            return
        await finish_purchase_roles(interaction, target, roles, True)

    async def remove(self, interaction: discord.Interaction):
        target = self._users.get(interaction.user.id)
        roles = self._roles.get(interaction.user.id, [])
        if target is None:
            await interaction.response.send_message(
                "Select the member first.", ephemeral=True)
            return
        await finish_purchase_roles(interaction, target, roles, False)


_ROLE_PANEL_VIEW = None


def get_role_panel_view():
    global _ROLE_PANEL_VIEW
    if _ROLE_PANEL_VIEW is None:
        _ROLE_PANEL_VIEW = RolePanelView()
    return _ROLE_PANEL_VIEW


class TicketPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        button = discord.ui.Button(
            label="📩 Open Ticket",
            style=discord.ButtonStyle.success,
            custom_id="ticket_open",
        )
        button.callback = self.open_ticket
        self.add_item(button)

    async def open_ticket(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        guild = interaction.guild
        if guild is None:
            await interaction.followup.send("Commands only work on a server.")
            return

        for ch in guild.text_channels:
            uid, _ = parse_topic(ch.topic)
            if uid == str(interaction.user.id):
                await interaction.followup.send(f"You already have a ticket open: {ch.mention}")
                return

        category = discord.utils.get(guild.categories, name=TICKET_CATEGORY) or None
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            interaction.user: discord.PermissionOverwrite(
                view_channel=True, send_messages=True, read_message_history=True,
                attach_files=True, embed_links=True, add_reactions=True),
        }
        for role_name in STAFF_ROLES:
            role = discord.utils.get(guild.roles, name=role_name)
            if role is not None:
                overwrites[role] = discord.PermissionOverwrite(
                    view_channel=True, send_messages=True, read_message_history=True,
                    attach_files=True, embed_links=True)

        base = f"ticket-{interaction.user.name}".lower()
        base = re.sub(r"[^a-z0-9._-]", "", base)[:80] or "ticket"
        name = base
        if discord.utils.get(guild.text_channels, name=name):
            name = f"{base}-{interaction.user.id % 10000}"

        try:
            channel = await guild.create_text_channel(
                name=name, category=category, overwrites=overwrites,
                topic=f"ticket:{interaction.user.id}", reason="New ticket")
        except discord.Forbidden:
            await interaction.followup.send("I don't have permission to create the ticket channel.")
            return

        embed = discord.Embed(
            title="🎫 New Ticket",
            description=(f"Hey {interaction.user.mention}!\n\n"
                         "Describe which product you want, the quantity and your preferred payment method.\n"
                         "A staff member will claim your ticket as soon as possible."),
            color=discord.Color.from_rgb(46, 204, 113),
        )
        support_role = discord.utils.get(guild.roles, name="Support")
        ping = interaction.user.mention + (f" <@&{support_role.id}>" if support_role else "")
        await channel.send(content=ping, embed=embed, view=TicketActionView())
        await interaction.followup.send(f"Ticket opened: {channel.mention}")


class VerifyLinkView(discord.ui.View):
    def __init__(self, url):
        super().__init__(timeout=None)
        self.add_item(discord.ui.Button(
            label="Verify",
            style=discord.ButtonStyle.link,
            url=url,
        ))


class VerifyView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        button = discord.ui.Button(
            label="Verify",
            style=discord.ButtonStyle.secondary,
            custom_id="verify_me",
        )
        button.callback = self.verify
        self.add_item(button)

    async def verify(self, interaction: discord.Interaction):
        guild = interaction.guild
        if guild is None:
            await interaction.response.send_message("This only works on a server.", ephemeral=True)
            return
        member_role = discord.utils.get(guild.roles, name="Member")
        if member_role is None:
            await interaction.response.send_message(
                "The Member role doesn't exist yet. Ask an admin.", ephemeral=True)
            return
        if member_role in interaction.user.roles:
            await interaction.response.send_message(
                "You are already verified! ✅", ephemeral=True)
            return
        try:
            await interaction.user.add_roles(member_role, reason="Verification")
        except discord.HTTPException:
            await interaction.response.send_message(
                "Couldn't assign the role. Ask an admin.", ephemeral=True)
            return
        success_view = discord.ui.View()
        success_view.add_item(discord.ui.Button(
            label="Open Discord",
            style=discord.ButtonStyle.link,
            url="https://discord.com/channels/1585157440553619480/1585162262870495384",
        ))
        await interaction.response.send_message(
            "### ✅ Success\nYou have successfully verified in **keddoo.plm**!\n"
            "You can close this page and go back to Discord.",
            ephemeral=True,
            view=success_view,
        )


class VouchModal(discord.ui.Modal, title="Leave a Vouch"):
    product = discord.ui.TextInput(
        label="Product bought",
        placeholder="e.g. Rust External, Steam Gen, HWID Spoofer",
        max_length=80,
        required=True,
    )
    rating = discord.ui.TextInput(
        label="Rating (1-5)",
        placeholder="5",
        min_length=1,
        max_length=1,
        required=True,
    )
    message = discord.ui.TextInput(
        label="Your vouch",
        style=discord.TextStyle.paragraph,
        placeholder="Tell others how it went: delivery speed, support, product quality...",
        max_length=500,
        required=True,
    )
    proof = discord.ui.TextInput(
        label="Proof link (optional)",
        placeholder="https://imgur.com/... or order / ticket ID",
        max_length=200,
        required=False,
    )

    async def on_submit(self, interaction: discord.Interaction):
        guild = interaction.guild
        if guild is None:
            await interaction.response.send_message("This only works on a server.", ephemeral=True)
            return
        raw_rating = str(self.rating.value).strip()
        if not raw_rating.isdigit() or not (1 <= int(raw_rating) <= 5):
            await interaction.response.send_message(
                "Rating must be a number from 1 to 5. Click **Leave a Vouch** and try again.",
                ephemeral=True,
            )
            return
        stars = int(raw_rating)
        product = str(self.product.value).strip()[:80]
        message = str(self.message.value).strip()[:500]
        proof = str(self.proof.value).strip()[:200]
        channel = get_vouch_channel(guild)
        if channel is None:
            await interaction.response.send_message(
                "The vouches channel is missing. Please tell an admin.", ephemeral=True)
            return

        await interaction.response.defer(ephemeral=True)

        stars_display = "⭐" * stars + "☆" * (5 - stars)
        embed = discord.Embed(
            title=f"{stars_display}  {stars}/5",
            description=message,
            color=discord.Color.from_rgb(52, 227, 125),
            timestamp=discord.utils.utcnow(),
        )
        embed.set_author(name=interaction.user.display_name, icon_url=interaction.user.display_avatar.url)
        embed.add_field(name="🛒 Product", value=product, inline=True)
        embed.add_field(name="⭐ Rating", value=f"{stars}/5", inline=True)
        if proof:
            proof_value = proof
            if re.match(r"^https?://", proof, re.IGNORECASE):
                proof_value = f"[View proof]({proof})"
            embed.add_field(name="🔗 Proof", value=proof_value[:1024], inline=False)
        embed.set_footer(text="keddoo.plm • Verified Vouch")

        try:
            posted = await channel.send(embed=embed)
        except discord.HTTPException:
            await interaction.followup.send(
                "Could not post your vouch right now. Please try again later.", ephemeral=True)
            return
        try:
            await posted.add_reaction("✅")
        except discord.HTTPException:
            pass
        print(f"[+] new vouch from {interaction.user} ({interaction.user.id}) {stars}/5")
        await interaction.followup.send(
            f"✅ Thanks for your vouch! It has been posted in {channel.mention}.", ephemeral=True)


class VouchPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        button = discord.ui.Button(
            label="Leave a Vouch",
            emoji="⭐",
            style=discord.ButtonStyle.success,
            custom_id="vouch_open",
        )
        button.callback = self.open_modal
        self.add_item(button)

    async def open_modal(self, interaction: discord.Interaction):
        await interaction.response.send_modal(VouchModal())


class StartGiveawayModal(discord.ui.Modal, title="Start a Giveaway"):
    prize = discord.ui.TextInput(
        label="Prize",
        placeholder="e.g. Rust External 1 month",
        max_length=100,
        required=True,
    )
    duration = discord.ui.TextInput(
        label="Duration (minutes)",
        placeholder="e.g. 60",
        min_length=1,
        max_length=5,
        required=True,
    )
    winners = discord.ui.TextInput(
        label="Number of winners",
        placeholder="1",
        default="1",
        max_length=2,
        required=True,
    )
    description = discord.ui.TextInput(
        label="Description (optional)",
        style=discord.TextStyle.paragraph,
        placeholder="Extra details about the prize or requirements...",
        max_length=300,
        required=False,
    )

    async def on_submit(self, interaction: discord.Interaction):
        guild = interaction.guild
        if guild is None:
            await interaction.response.send_message("This only works on a server.", ephemeral=True)
            return
        if not has_staff(interaction.user):
            await interaction.response.send_message(
                "Only staff can start giveaways.", ephemeral=True)
            return
        prize = str(self.prize.value).strip()[:100]
        raw_duration = str(self.duration.value).strip()
        raw_winners = str(self.winners.value).strip() or "1"
        if not prize:
            await interaction.response.send_message("Please enter a prize.", ephemeral=True)
            return
        if not raw_duration.isdigit() or not (1 <= int(raw_duration) <= 10080):
            await interaction.response.send_message(
                "Duration must be a number of minutes between 1 and 10080 (7 days).",
                ephemeral=True)
            return
        if not raw_winners.isdigit() or not (1 <= int(raw_winners) <= 10):
            await interaction.response.send_message(
                "Number of winners must be between 1 and 10.", ephemeral=True)
            return
        channel = get_giveaway_channel(guild)
        if channel is None:
            await interaction.response.send_message(
                "The giveaways channel is missing. Please tell an admin.", ephemeral=True)
            return

        await interaction.response.defer(ephemeral=True)

        gid = secrets.token_hex(5)
        minutes = int(raw_duration)
        ends_at = time.time() + minutes * 60
        state = {
            "channel_id": channel.id,
            "message_id": 0,
            "guild_id": guild.id,
            "prize": prize,
            "description": str(self.description.value or "").strip()[:300],
            "winners": int(raw_winners),
            "ends_at": ends_at,
            "host_id": interaction.user.id,
            "host_name": getattr(interaction.user, "display_name", str(interaction.user)),
            "entrants": [],
        }
        embed = build_giveaway_embed(state)
        view = GiveawayEntryView(gid)
        try:
            posted = await channel.send(embed=embed, view=view)
        except discord.HTTPException:
            await interaction.followup.send(
                "Could not start the giveaway right now. Please try again later.", ephemeral=True)
            return
        state["message_id"] = posted.id
        GIVEAWAYS[gid] = state
        save_giveaways()
        GIVEAWAY_TASKS[gid] = asyncio.create_task(finish_giveaway(gid, minutes * 60))
        print(f"[+] giveaway started: {prize} ({minutes}m, {raw_winners} winners) in #{channel.name}")
        await interaction.followup.send(
            f"🎉 Giveaway started in {channel.mention}! It ends <t:{int(ends_at)}:R>.",
            ephemeral=True)


class GiveawayEntryView(discord.ui.View):
    def __init__(self, giveaway_id, disabled=False):
        super().__init__(timeout=None)
        enter = discord.ui.Button(
            label="Enter Giveaway",
            emoji="🎉",
            style=discord.ButtonStyle.success,
            custom_id=f"giveaway_enter:{giveaway_id}",
            disabled=disabled,
        )
        enter.callback = self.enter
        leave = discord.ui.Button(
            label="Leave Giveaway",
            style=discord.ButtonStyle.secondary,
            custom_id=f"giveaway_leave:{giveaway_id}",
            disabled=disabled,
        )
        leave.callback = self.leave
        self.giveaway_id = giveaway_id
        self.add_item(enter)
        self.add_item(leave)

    async def enter(self, interaction: discord.Interaction):
        state = GIVEAWAYS.get(self.giveaway_id)
        if state is None or time.time() >= float(state.get("ends_at", 0)):
            await interaction.response.send_message(
                "This giveaway has ended.", ephemeral=True)
            return
        entrants = state.setdefault("entrants", [])
        if interaction.user.id in entrants:
            await interaction.response.send_message(
                f"You're already entered in the **{state['prize']}** giveaway. Good luck!",
                ephemeral=True)
            return
        entrants.append(interaction.user.id)
        save_giveaways()
        await interaction.response.send_message(
            f"🎉 You're entered in the **{state['prize']}** giveaway! Good luck!",
            ephemeral=True)

    async def leave(self, interaction: discord.Interaction):
        state = GIVEAWAYS.get(self.giveaway_id)
        if state is None or time.time() >= float(state.get("ends_at", 0)):
            await interaction.response.send_message(
                "This giveaway has ended.", ephemeral=True)
            return
        entrants = state.setdefault("entrants", [])
        if interaction.user.id not in entrants:
            await interaction.response.send_message(
                "You're not entered in this giveaway.", ephemeral=True)
            return
        entrants.remove(interaction.user.id)
        save_giveaways()
        await interaction.response.send_message(
            "You left the giveaway. You can enter again any time before it ends.",
            ephemeral=True)


class GiveawayPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        button = discord.ui.Button(
            label="Start Giveaway",
            emoji="🎁",
            style=discord.ButtonStyle.primary,
            custom_id="giveaway_start",
        )
        button.callback = self.start
        self.add_item(button)

    async def start(self, interaction: discord.Interaction):
        if not has_staff(interaction.user):
            await interaction.response.send_message(
                "Only staff can start giveaways.", ephemeral=True)
            return
        await interaction.response.send_modal(StartGiveawayModal())


class TicketActionView(discord.ui.View):
    def __init__(self, claim_disabled=False):
        super().__init__(timeout=None)
        claim = discord.ui.Button(
            label="🙋 Claim Ticket",
            style=discord.ButtonStyle.secondary,
            custom_id="ticket_claim",
            disabled=claim_disabled,
        )
        claim.callback = self.claim_ticket
        roles = discord.ui.Button(
            label="🎭 Assign Roles",
            style=discord.ButtonStyle.primary,
            custom_id="ticket_roles",
        )
        roles.callback = self.assign_roles
        close = discord.ui.Button(
            label="🔒 Close Ticket",
            style=discord.ButtonStyle.danger,
            custom_id="ticket_close",
        )
        close.callback = self.close_ticket
        self.add_item(claim)
        self.add_item(roles)
        self.add_item(close)

    async def assign_roles(self, interaction: discord.Interaction):
        channel = interaction.channel
        uid, _ = parse_topic(getattr(channel, "topic", None))
        if not has_staff(interaction.user):
            await interaction.response.send_message(
                "Only staff can assign purchase roles.", ephemeral=True)
            return
        if uid is None:
            await interaction.response.send_message(
                "This channel is not a valid ticket.", ephemeral=True)
            return
        guild = interaction.guild
        member = await resolve_member(guild, uid)
        if member is None:
            await interaction.response.send_message(
                "The ticket owner is no longer on the server.", ephemeral=True)
            return
        await interaction.response.send_message(
            f"Select what **{member.display_name}** bought, then click "
            "**Assign Roles** or **Remove Roles**.",
            view=TicketRoleView(int(uid)),
            ephemeral=True,
        )

    async def claim_ticket(self, interaction: discord.Interaction):
        channel = interaction.channel
        uid, claimed = parse_topic(getattr(channel, "topic", None))
        if not has_staff(interaction.user):
            await interaction.response.send_message(
                "Only staff can claim a ticket.", ephemeral=True)
            return
        if uid is None:
            await interaction.response.send_message(
                "This channel is not a valid ticket.", ephemeral=True)
            return
        if claimed:
            await interaction.response.send_message(
                f"This ticket was already claimed by <@{claimed}>.", ephemeral=True)
            return
        await channel.edit(topic=f"ticket:{uid}|claimed:{interaction.user.id}")
        embed = discord.Embed(
            title="🎫 Ticket Claimed",
            description=f"Ticket opened by <@{uid}>.\nClaimed by {interaction.user.mention}.",
            color=discord.Color.from_rgb(230, 126, 34),
        )
        await interaction.response.edit_message(embed=embed, view=TicketActionView(claim_disabled=True))

    async def close_ticket(self, interaction: discord.Interaction):
        channel = interaction.channel
        uid, _ = parse_topic(getattr(channel, "topic", None))
        staff = has_staff(interaction.user)
        if not (staff or (uid is not None and uid == str(interaction.user.id))):
            await interaction.response.send_message(
                "You don't have permission to close this ticket.", ephemeral=True)
            return
        await interaction.response.send_message(
            f"🔒 Ticket closed by {interaction.user.mention}. Channel will be deleted in 3 seconds...")
        await asyncio.sleep(1)
        try:
            await send_transcript(channel, interaction.guild, interaction.user)
        except Exception:
            pass
        await asyncio.sleep(2)
        try:
            await channel.delete(reason=f"Ticket closed by {interaction.user}")
        except Exception:
            pass


async def send_transcript(channel, guild, closer):
    logs = discord.utils.get(guild.text_channels, name="📁・logs") or \
        discord.utils.get(guild.text_channels, name="logs")
    if logs is None:
        return
    lines = [f"Ticket transcript: #{channel.name}", f"Closed by: {closer}", "-" * 40]
    async for m in channel.history(limit=500, oldest_first=True):
        ts = m.created_at.strftime("%Y-%m-%d %H:%M")
        content = m.content or ""
        atts = " ".join(a.url for a in m.attachments)
        if atts:
            content = f"{content} [files: {atts}]"
        lines.append(f"[{ts}] {m.author}: {content}")
    data = "\n".join(lines).encode("utf-8")
    await logs.send(file=discord.File(fp=io.BytesIO(data), filename=f"{channel.name}.txt"))


async def ensure_role(guild, name, color, perms, hoist):
    role = discord.utils.get(guild.roles, name=name)
    if role is None:
        role = await guild.create_role(name=name, colour=color, permissions=perms, hoist=hoist, reason="Auto setup")
        print(f"  [+] role created: {name}")
    else:
        await role.edit(colour=color, permissions=perms, hoist=hoist, reason="Auto setup")
        print(f"  [=] role exists: {name}")
    return role


def same_overwrites(ch, overwrites):
    if overwrites is None:
        return True
    current = dict(ch.overwrites)
    if set(current.keys()) != set(overwrites.keys()):
        return False
    return all(current[k] == v for k, v in overwrites.items())


async def ensure_category(guild, name, overwrites=None):
    cat = discord.utils.get(guild.categories, name=name)
    if cat is None:
        old_name = None
        for old in CATEGORY_ALIASES.get(name, []):
            cat = discord.utils.get(guild.categories, name=old)
            if cat is not None:
                old_name = old
                break
        if cat is not None:
            kwargs = {"name": name, "reason": "Auto setup"}
            if overwrites is not None:
                kwargs["overwrites"] = overwrites
            cat = await cat.edit(**kwargs)
            print(f"[~] category renamed: {old_name} -> {name}")
            return cat
        kwargs = {"name": name, "reason": "Auto setup"}
        if overwrites is not None:
            kwargs["overwrites"] = overwrites
        cat = await guild.create_category(**kwargs)
        print(f"[+] category created: {name}")
    else:
        if overwrites is not None and not same_overwrites(cat, overwrites):
            await cat.edit(overwrites=overwrites, reason="Auto setup")
        print(f"[=] category exists: {name}")
    return cat


async def ensure_text_channel(guild, name, category, overwrites=None):
    ch = discord.utils.get(guild.text_channels, name=name)
    if ch is None:
        old_name = None
        for old in CHANNEL_ALIASES.get(name, []):
            ch = discord.utils.get(guild.text_channels, name=old)
            if ch is not None:
                old_name = old
                break
        if ch is not None:
            kwargs = {"name": name, "category": category, "reason": "Auto setup"}
            if overwrites is not None:
                kwargs["overwrites"] = overwrites
            ch = await ch.edit(**kwargs)
            print(f"  [~] channel renamed: {old_name} -> #{name}")
            return ch
        kwargs = {"name": name, "category": category, "reason": "Auto setup"}
        if overwrites is not None:
            kwargs["overwrites"] = overwrites
        ch = await guild.create_text_channel(**kwargs)
        print(f"  [+] channel created: #{name}")
    else:
        changed = False
        if ch.category_id != category.id:
            await ch.edit(category=category, reason="Auto setup")
            changed = True
        if overwrites is not None and not same_overwrites(ch, overwrites):
            try:
                await ch.edit(overwrites=overwrites, reason="Auto setup")
                changed = True
            except discord.HTTPException as exc:
                print(f"  [!] couldn't lock overwrites on #{name}: {exc}")
        print(f"  [=] channel exists: #{name}" + (" (updated)" if changed else ""))
    return ch


async def remove_default_channels(guild):
    for cat_name in ("Text channels", "Voice channels"):
        cat = discord.utils.get(guild.categories, name=cat_name)
        if cat is not None:
            try:
                await cat.delete(reason="Auto setup: default category cleanup")
                print(f"[-] removed default category: {cat_name}")
            except discord.HTTPException as exc:
                print(f"[!] couldn't remove category {cat_name}: {exc}")
    for ch in list(guild.text_channels) + list(guild.voice_channels):
        if ch.category is None and ch.name in ("general", "General"):
            try:
                await ch.delete(reason="Auto setup: default channel cleanup")
                print(f"[-] removed default channel: #{ch.name}")
            except discord.HTTPException as exc:
                print(f"[!] couldn't remove channel #{ch.name}: {exc}")


async def ensure_voice_channel(guild, name, category):
    ch = discord.utils.get(guild.voice_channels, name=name)
    if ch is None:
        ch = await guild.create_voice_channel(name=name, category=category, reason="Auto setup")
        print(f"  [+] voice channel created: {name}")
    else:
        if ch.category_id != category.id:
            await ch.edit(category=category, reason="Auto setup")
        print(f"  [=] voice channel exists: {name}")
    return ch


def content_category_overwrites(guild, roles):
    ow = {guild.default_role: discord.PermissionOverwrite(view_channel=False)}
    for rn in CONTENT_ROLES:
        role = roles.get(rn) or discord.utils.get(guild.roles, name=rn)
        if role is not None:
            ow[role] = discord.PermissionOverwrite(view_channel=True)
    return ow


LOCKED_OUT = discord.PermissionOverwrite(
    view_channel=False, send_messages=False, read_message_history=False,
    add_reactions=False, attach_files=False, embed_links=False,
    mention_everyone=False, send_tts_messages=False)


def public_overwrites(guild, mode, roles=None):
    roles = roles or {}
    if mode == "open":
        chat = discord.PermissionOverwrite(
            view_channel=True, read_message_history=True, send_messages=True,
            add_reactions=True, attach_files=True, embed_links=True)
        ow = {guild.default_role: LOCKED_OUT}
        for rn in CONTENT_ROLES:
            role = roles.get(rn) or discord.utils.get(guild.roles, name=rn)
            if role is not None:
                ow[role] = chat
        return ow
    if mode == "react":
        perm = discord.PermissionOverwrite(
            view_channel=True, read_message_history=True, send_messages=False, add_reactions=True)
    else:
        perm = discord.PermissionOverwrite(
            view_channel=True, read_message_history=True, send_messages=False, add_reactions=False)
    ow = {guild.default_role: discord.PermissionOverwrite(view_channel=False)}
    for rn in READONLY_ROLES:
        role = roles.get(rn) or discord.utils.get(guild.roles, name=rn)
        if role is not None:
            ow[role] = perm
    return ow


def staff_overwrites(guild, roles):
    ow = {guild.default_role: discord.PermissionOverwrite(view_channel=False)}
    for rn in STAFF_ROLES:
        ow[roles[rn]] = discord.PermissionOverwrite(
            view_channel=True, send_messages=True, read_message_history=True,
            attach_files=True, embed_links=True)
    return ow


async def ensure_panel(guild):
    ch = discord.utils.get(guild.text_channels, name=TICKET_PANEL_CHANNEL)
    if ch is None:
        print("[!] ticket panel channel not found")
        return
    embed = discord.Embed(
        title="🎫 Support & Orders",
        description=("Click the button below to open a ticket.\n\n"
                     "A private channel will be created, visible only to you and staff.\n\n"
                     "• Orders and product delivery\n"
                     "• Questions about products\n"
                     "• After-sales support"),
        color=discord.Color.from_rgb(46, 204, 113),
    )
    embed.set_footer(text="One open ticket per user.")
    view = TicketPanelView()

    msg = None
    if os.path.exists(PANEL_FILE):
        try:
            with open(PANEL_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            msg = await ch.fetch_message(int(data.get("message_id", 0)))
        except Exception:
            msg = None
    if msg is None:
        try:
            async for m in ch.history(limit=50):
                if m.author != client.user or not m.components:
                    continue
                found = any(
                    getattr(c, "custom_id", "") == "ticket_open"
                    for row in m.components for c in row.children
                )
                if found:
                    msg = m
                    break
        except Exception:
            pass
    if msg is None:
        msg = await ch.send(embed=embed, view=view)
        print(f"[+] ticket panel sent to #{TICKET_PANEL_CHANNEL}")
    else:
        await msg.edit(embed=embed, view=view)
        print("[=] existing ticket panel updated")
    with open(PANEL_FILE, "w", encoding="utf-8") as f:
        json.dump({"channel_id": ch.id, "message_id": msg.id}, f)


def build_rules_embed(guild, ticket_mention):
    embed = discord.Embed(
        title="📜 Server Rules",
        description=(
            "**1. Respect everyone.**\n"
            "Be kind and respectful to all members and staff. No harassment, hate speech, "
            "discrimination, insults or personal attacks.\n\n"
            "**2. No NSFW or disturbing content.**\n"
            "Pornography, gore, shock content and links to it are forbidden. Usernames, avatars, "
            "banners, nicknames and statuses must stay clean.\n\n"
            "**3. No inappropriate language.**\n"
            "Excessive swearing, racism, toxic behavior or intentionally provoking others is not allowed.\n\n"
            "**4. No spam or mass mentions.**\n"
            "Do not flood messages, emojis or ping members/staff. Do not advertise other servers, "
            "programs, websites or services — including in DMs.\n\n"
            "**5. Use the right channels.**\n"
            "Keep discussions in the correct channels. For orders, questions or support, "
            f"open a ticket in {ticket_mention}.\n\n"
            "**6. Follow Discord's Community Guidelines & Terms of Service.**\n"
            "https://discord.com/guidelines\n"
            "https://discord.com/terms\n\n"
            "**7. Respect staff.**\n"
            "Follow staff instructions. Breaking the rules may result in a warning, mute, kick or ban."
        ),
        color=discord.Color.from_rgb(230, 126, 34),
    )
    author = {"name": "keddoo.plm"}
    if guild.icon:
        author["icon_url"] = guild.icon.url
    embed.set_author(**author)
    embed.set_footer(text="keddoo.plm • Thanks for helping us keep our community safe!")
    return embed


async def ensure_rules(guild):
    ch = discord.utils.get(guild.text_channels, name=RULES_CHANNEL)
    if ch is None:
        print("[!] rules channel not found")
        return
    ticket = discord.utils.get(guild.text_channels, name=TICKET_PANEL_CHANNEL)
    ticket_mention = ticket.mention if ticket else "#🎫・open-ticket"
    embed = build_rules_embed(guild, ticket_mention)

    msg = None
    if os.path.exists(RULES_PANEL_FILE):
        try:
            with open(RULES_PANEL_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            msg = await ch.fetch_message(int(data.get("message_id", 0)))
        except Exception:
            msg = None
    if msg is None:
        try:
            async for m in ch.history(limit=50):
                if m.author != client.user:
                    continue
                if any((e.title or "") == "📜 Server Rules" for e in m.embeds):
                    msg = m
                    break
        except Exception:
            pass
    if msg is None:
        msg = await ch.send(embed=embed)
        print(f"[+] rules panel sent to #{RULES_CHANNEL}")
    else:
        await msg.edit(embed=embed)
        print("[=] existing rules panel updated")
    with open(RULES_PANEL_FILE, "w", encoding="utf-8") as f:
        json.dump({"channel_id": ch.id, "message_id": msg.id}, f)


async def ensure_verify(guild, roles):
    verify_ow = {
        guild.default_role: discord.PermissionOverwrite(
            view_channel=True, read_message_history=True, send_messages=False, add_reactions=False),
    }
    cat = await ensure_category(guild, VERIFY_CATEGORY, verify_ow)
    try:
        await cat.edit(position=0, reason="Auto setup")
    except discord.HTTPException:
        pass
    ch = await ensure_text_channel(guild, VERIFY_CHANNEL, cat, overwrites=None)
    if ch is None:
        return
    embed = discord.Embed(
        title="🔐 Verification Required",
        description=("Please click the Verify button above to verify that you're not a bot "
                     "and gain access to our Discord server.\n\n"
                     "Thank you for helping us keep our community safe!"),
        color=discord.Color.from_rgb(88, 101, 242),
    )
    public_url = get_public_url()
    if public_url:
        verify_url = f"{public_url}/verify"
        view = VerifyLinkView(verify_url)
        print(f"[i] verification button links to {verify_url}")
    else:
        view = VerifyView()
        print("[i] PUBLIC_URL / RENDER_EXTERNAL_URL not set: Verify button uses interactive fallback.")

    msg = None
    if os.path.exists(VERIFY_PANEL_FILE):
        try:
            with open(VERIFY_PANEL_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            msg = await ch.fetch_message(int(data.get("message_id", 0)))
        except Exception:
            msg = None
    if msg is None:
        try:
            async for m in ch.history(limit=50):
                if m.author != client.user or not m.components:
                    continue
                found = any(
                    getattr(c, "custom_id", "") == "verify_me" or getattr(c, "label", "") == "Verify"
                    for row in m.components for c in row.children
                )
                if found:
                    msg = m
                    break
        except Exception:
            pass
    if msg is None:
        msg = await ch.send(embed=embed, view=view)
        print(f"[+] verification panel sent to #{VERIFY_CHANNEL}")
    else:
        await msg.edit(embed=embed, view=view)
        print("[=] existing verification panel updated")
    with open(VERIFY_PANEL_FILE, "w", encoding="utf-8") as f:
        json.dump({"channel_id": ch.id, "message_id": msg.id}, f)


def build_vouch_embed():
    embed = discord.Embed(
        title="⭐ Vouches — keddoo.plm",
        description=(
            "Bought something from us? Leave a vouch and let the community know how it went!\n\n"
            "**How to vouch:**\n"
            "1. Click **Leave a Vouch** below.\n"
            "2. Fill in the product you bought and a rating from 1 to 5.\n"
            "3. Write a short review about delivery, support and quality.\n"
            "4. Add a proof link if you have one (optional).\n\n"
            "Your vouch will be posted in this channel automatically."
        ),
        color=discord.Color.from_rgb(52, 227, 125),
    )
    embed.set_footer(text="keddoo.plm • Real vouches from real clients")
    return embed


async def ensure_vouch_panel(guild):
    ch = get_vouch_channel(guild)
    if ch is None:
        print("[!] vouches channel not found")
        return
    embed = build_vouch_embed()
    view = VouchPanelView()

    msg = None
    if os.path.exists(VOUCH_PANEL_FILE):
        try:
            with open(VOUCH_PANEL_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            msg = await ch.fetch_message(int(data.get("message_id", 0)))
        except Exception:
            msg = None
    if msg is None:
        try:
            async for m in ch.history(limit=50):
                if m.author != client.user or not m.components:
                    continue
                found = any(
                    getattr(c, "custom_id", "") == "vouch_open"
                    for row in m.components for c in row.children
                )
                if found:
                    msg = m
                    break
        except Exception:
            pass
    if msg is None:
        msg = await ch.send(embed=embed, view=view)
        print(f"[+] vouch panel sent to #{VOUCH_CHANNEL}")
    else:
        await msg.edit(embed=embed, view=view)
        print("[=] existing vouch panel updated")
    with open(VOUCH_PANEL_FILE, "w", encoding="utf-8") as f:
        json.dump({"channel_id": ch.id, "message_id": msg.id}, f)
    try:
        await msg.pin(reason="Vouch panel")
    except discord.HTTPException:
        pass


def build_giveaway_embed(state, ended=False, winners=None):
    ends_at = int(float(state.get("ends_at", 0)))
    prize = str(state.get("prize", "Giveaway"))[:256]
    winners_count = int(state.get("winners", 1))
    description = str(state.get("description", "") or "").strip()
    if ended:
        embed = discord.Embed(
            title=f"🎁 GIVEAWAY ENDED — {prize}",
            color=discord.Color.from_rgb(120, 130, 145),
        )
        parts = []
        if description:
            parts.append(description)
        if winners:
            parts.append("**Winners:** " + ", ".join(f"<@{uid}>" for uid in winners))
        else:
            parts.append("**Winners:** No entries — no winners this time.")
        embed.description = "\n\n".join(parts)
        embed.add_field(name="🎁 Prize", value=prize, inline=True)
        embed.add_field(name="👑 Winners", value=str(winners_count), inline=True)
        embed.add_field(name="🏁 Ended", value=f"<t:{ends_at}:f>", inline=True)
    else:
        embed = discord.Embed(
            title=f"🎁 GIVEAWAY — {prize}",
            description=((description + "\n\n") if description else "") +
                        "Click **Enter Giveaway** below to participate!\nGood luck! 🍀",
            color=discord.Color.from_rgb(241, 196, 15),
        )
        embed.add_field(name="🎁 Prize", value=prize, inline=True)
        embed.add_field(name="👑 Winners", value=str(winners_count), inline=True)
        embed.add_field(name="⏳ Ends", value=f"<t:{ends_at}:R>\n<t:{ends_at}:f>", inline=False)
    host_name = str(state.get("host_name", "") or "").strip()
    if host_name:
        embed.add_field(name="🎤 Hosted by", value=host_name[:1024], inline=True)
    embed.set_footer(text="keddoo.plm • Giveaways")
    return embed


def save_giveaways():
    try:
        with open(GIVEAWAY_STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(GIVEAWAYS, f, indent=2)
    except OSError as exc:
        print(f"[!] couldn't save giveaways: {exc}")


def load_giveaways():
    GIVEAWAYS.clear()
    if not os.path.exists(GIVEAWAY_STATE_FILE):
        return
    try:
        with open(GIVEAWAY_STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            for gid, state in data.items():
                if isinstance(state, dict):
                    state.setdefault("entrants", [])
                    GIVEAWAYS[str(gid)] = state
    except Exception as exc:
        print(f"[!] couldn't load giveaways: {exc}")


async def finish_giveaway(gid, delay=0):
    state = GIVEAWAYS.get(gid)
    if state is None:
        return
    try:
        if delay and delay > 0:
            await asyncio.sleep(delay)
        channel = client.get_channel(int(state["channel_id"]))
        if channel is None:
            channel = await client.fetch_channel(int(state["channel_id"]))
        entrants = [int(uid) for uid in state.get("entrants", [])]
        winners_count = int(state.get("winners", 1))
        winners = random.sample(entrants, min(winners_count, len(entrants))) if entrants else []
        try:
            msg = await channel.fetch_message(int(state["message_id"]))
            await msg.edit(
                embed=build_giveaway_embed(state, ended=True, winners=winners),
                view=GiveawayEntryView(gid, disabled=True),
            )
        except discord.HTTPException as exc:
            print(f"[!] couldn't update giveaway message {gid}: {exc}")
        if winners:
            mentions = ", ".join(f"<@{uid}>" for uid in winners)
            announce = f"🎉 Congratulations {mentions}! You won **{state['prize']}**!"
        else:
            announce = f"The giveaway for **{state['prize']}** ended with no entries."
        await channel.send(announce, allowed_mentions=discord.AllowedMentions(users=True))
        print(f"[+] giveaway ended: {state['prize']} — winners: {winners}")
    except asyncio.CancelledError:
        GIVEAWAY_TASKS.pop(gid, None)
        raise
    except Exception as exc:
        print(f"[!] giveaway {gid} failed to finish: {exc}")
    GIVEAWAYS.pop(gid, None)
    GIVEAWAY_TASKS.pop(gid, None)
    save_giveaways()


def restore_giveaways():
    load_giveaways()
    if not GIVEAWAYS:
        return
    now = time.time()
    for gid, state in list(GIVEAWAYS.items()):
        try:
            client.add_view(GiveawayEntryView(gid))
        except Exception as exc:
            print(f"[!] couldn't restore giveaway view {gid}: {exc}")
        delay = max(0.0, float(state.get("ends_at", 0)) - now)
        GIVEAWAY_TASKS[gid] = asyncio.create_task(finish_giveaway(gid, delay))
    print(f"[i] restored {len(GIVEAWAYS)} active giveaway(s)")


def build_giveaway_panel_embed():
    embed = discord.Embed(
        title="🎁 Giveaways — Staff Panel",
        description=(
            "Staff only — this panel is hidden from regular members.\n\n"
            "**How to start a giveaway:**\n"
            "1. Click **Start Giveaway** below.\n"
            "2. Enter the prize, duration in minutes and number of winners.\n"
            "3. The bot posts the giveaway in #🎁・giveaways automatically and picks the winners when time runs out."
        ),
        color=discord.Color.from_rgb(241, 196, 15),
    )
    embed.set_footer(text="keddoo.plm • Staff Giveaways")
    return embed


async def ensure_giveaway_panel(guild):
    ch = get_giveaway_panel_channel(guild)
    if ch is None:
        print("[!] giveaway staff panel channel not found")
        return
    embed = build_giveaway_panel_embed()
    view = GiveawayPanelView()

    msg = None
    if os.path.exists(GIVEAWAY_PANEL_FILE):
        try:
            with open(GIVEAWAY_PANEL_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            msg = await ch.fetch_message(int(data.get("message_id", 0)))
        except Exception:
            msg = None
    if msg is None:
        try:
            async for m in ch.history(limit=50):
                if m.author != client.user or not m.components:
                    continue
                found = any(
                    getattr(c, "custom_id", "") == "giveaway_start"
                    for row in m.components for c in row.children
                )
                if found:
                    msg = m
                    break
        except Exception:
            pass
    if msg is None:
        msg = await ch.send(embed=embed, view=view)
        print(f"[+] giveaway staff panel sent to #{GIVEAWAY_PANEL_CHANNEL}")
    else:
        await msg.edit(embed=embed, view=view)
        print("[=] existing giveaway staff panel updated")
    with open(GIVEAWAY_PANEL_FILE, "w", encoding="utf-8") as f:
        json.dump({"channel_id": ch.id, "message_id": msg.id}, f)
    try:
        await msg.pin(reason="Giveaway staff panel")
    except discord.HTTPException:
        pass


def build_giveaway_teaser_embed():
    embed = discord.Embed(
        title="🎁 Giveaways — keddoo.plm",
        description=GIVEAWAY_TEASER,
        color=discord.Color.from_rgb(241, 196, 15),
    )
    embed.set_footer(text="keddoo.plm • Giveaways")
    return embed


async def ensure_giveaway_teaser(guild):
    ch = get_giveaway_channel(guild)
    if ch is None:
        print("[!] giveaways channel not found")
        return
    embed = build_giveaway_teaser_embed()

    msg = None
    if os.path.exists(GIVEAWAY_TEASER_FILE):
        try:
            with open(GIVEAWAY_TEASER_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            msg = await ch.fetch_message(int(data.get("message_id", 0)))
        except Exception:
            msg = None
    if msg is None:
        try:
            async for m in ch.history(limit=50):
                if m.author != client.user:
                    continue
                has_start = any(
                    getattr(c, "custom_id", "") == "giveaway_start"
                    for row in m.components for c in row.children
                )
                has_teaser = any(
                    (e.title or "") == "🎁 Giveaways — keddoo.plm"
                    and (e.description or "").strip() == GIVEAWAY_TEASER
                    for e in m.embeds
                )
                if has_start or has_teaser:
                    msg = m
                    break
        except Exception:
            pass
    if msg is None:
        msg = await ch.send(embed=embed)
        print(f"[+] giveaway teaser sent to #{GIVEAWAY_CHANNEL}")
    else:
        await msg.edit(embed=embed, view=None)
        print("[=] giveaway teaser updated")
    with open(GIVEAWAY_TEASER_FILE, "w", encoding="utf-8") as f:
        json.dump({"channel_id": ch.id, "message_id": msg.id}, f)
    try:
        await msg.pin(reason="Giveaway announcement")
    except discord.HTTPException:
        pass


def build_store_embed():
    embed = discord.Embed(
        title="keddoo.plm — For the best, by the best",
        description=("Premium products. Instant delivery.\n"
                     "Browse the catalog, pick your plan and order directly on our website."),
        color=discord.Color.from_rgb(52, 227, 125),
    )
    embed.add_field(name="🌐 Website", value=STORE_URL, inline=False)
    embed.add_field(name="💳 Payment methods", value="PayPal · Card · Paysafecard · Revolut", inline=True)
    embed.add_field(name="⚡ Delivery", value="Instant after payment", inline=True)
    embed.set_footer(text="keddoo.plm — Official Store")
    return embed


def build_store_content():
    return (
        "# 📦 keddoo.plm — Official Store\n\n"
        f"**🛒 Shop online:** {STORE_URL}\n\n"
        "Premium digital products with **instant delivery**:\n"
        "- 🎮 Steam Gen & Steam NFA\n"
        "- 🛡️ HWID Spoofer & Reported HWID Spoofer\n"
        "- 🧱 Rob Run External / Internal + Spoofer\n"
        "- 🎯 Fortnite External\n"
        "- 🔫 Rust External & Rust Internal\n\n"
        "💳 **Payments:** PayPal · Card · Paysafecard · Revolut\n"
        "🌍 **Currencies:** RON · EUR · USD (auto-detected)\n"
        "⚡ **Instant delivery** after payment · 24/7 support in tickets\n\n"
        "> Choose a product on the site, add it to your cart and place your order — "
        "then open a ticket to finish payment and receive your product."
    )


class StoreLinkView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(discord.ui.Button(
            label="Open Store",
            style=discord.ButtonStyle.link,
            url=STORE_URL,
        ))


async def ensure_store_message(guild):
    ch = get_products_channel(guild)
    if ch is None:
        print("[!] products channel not found")
        return
    content = build_store_content()
    embed = build_store_embed()
    view = StoreLinkView()

    msg = None
    if os.path.exists(PRODUCTS_PANEL_FILE):
        try:
            with open(PRODUCTS_PANEL_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            msg = await ch.fetch_message(int(data.get("message_id", 0)))
        except Exception:
            msg = None
    if msg is None:
        try:
            async for m in ch.history(limit=50):
                if m.author != client.user:
                    continue
                if any((e.title or "") == "keddoo.plm — For the best, by the best" for e in m.embeds):
                    msg = m
                    break
        except Exception:
            pass
    if msg is None:
        msg = await ch.send(content=content, embed=embed, view=view)
        print(f"[+] store panel sent to #{PRODUCTS_CHANNEL}")
    else:
        await msg.edit(content=content, embed=embed, view=view)
        print("[=] existing store panel updated")
    with open(PRODUCTS_PANEL_FILE, "w", encoding="utf-8") as f:
        json.dump({"channel_id": ch.id, "message_id": msg.id}, f)
    try:
        await msg.pin(reason="Store panel")
    except discord.HTTPException:
        pass


def get_role_panel_channel(guild):
    return discord.utils.get(guild.text_channels, name=ROLE_PANEL_CHANNEL)


def build_role_panel_embed():
    embed = discord.Embed(
        title="🎭 Purchase Roles — Staff Panel",
        description=(
            "Give or remove customer roles after a purchase.\n\n"
            "1. Select the member.\n"
            "2. Select the role(s) they bought.\n"
            "3. Click **Assign Roles** or **Remove Roles**.\n\n"
            "**Customer roles:**\n"
            + "\n".join(f"• {name}" for name in PURCHASE_ROLE_NAMES)
            + "\n\nIn tickets, staff can use the **Assign Roles** button on the ticket message instead."
        ),
        color=discord.Color.from_rgb(155, 89, 182),
    )
    embed.set_footer(text="keddoo.plm • Purchase Roles")
    return embed


async def ensure_role_panel(guild):
    ch = get_role_panel_channel(guild)
    if ch is None:
        print("[!] role panel channel not found")
        return
    embed = build_role_panel_embed()
    view = get_role_panel_view()

    msg = None
    if os.path.exists(ROLE_PANEL_FILE):
        try:
            with open(ROLE_PANEL_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            msg = await ch.fetch_message(int(data.get("message_id", 0)))
        except Exception:
            msg = None
    if msg is None:
        try:
            async for m in ch.history(limit=50):
                if m.author != client.user or not m.components:
                    continue
                found = any(
                    getattr(c, "custom_id", "") == "role_panel_assign"
                    for row in m.components for c in row.children
                )
                if found:
                    msg = m
                    break
        except Exception:
            pass
    if msg is None:
        msg = await ch.send(embed=embed, view=view)
        print(f"[+] purchase role panel sent to #{ROLE_PANEL_CHANNEL}")
    else:
        await msg.edit(embed=embed, view=view)
        print("[=] purchase role panel updated")
    with open(ROLE_PANEL_FILE, "w", encoding="utf-8") as f:
        json.dump({"channel_id": ch.id, "message_id": msg.id}, f)
    try:
        await msg.pin(reason="Purchase role panel")
    except discord.HTTPException:
        pass


async def setup(guild):
    print("\n=== ROLES ===")
    roles = {}
    for name, color, perms, hoist in ROLES:
        roles[name] = await ensure_role(guild, name, color, perms, hoist)
    for name, color in PURCHASE_ROLES:
        roles[name] = await ensure_role(guild, name, color, discord.Permissions.none(), True)
    try:
        bot_role = guild.me.top_role if guild.me else None
        max_pos = len(guild.roles) - 1
        if bot_role is not None and not bot_role.is_default() and bot_role.position != max_pos:
            try:
                await guild.edit_role_positions(positions={bot_role: max_pos}, reason="Auto setup")
            except discord.HTTPException:
                pass
        await guild.edit_role_positions(
            positions={roles[n]: p for n, p in POSITIONS.items()}, reason="Auto setup")
        print("[+] role order set")
    except discord.HTTPException:
        print("[!] couldn't set role order (move the bot role higher in Server Settings -> Roles)")

    try:
        owner = guild.owner or await guild.fetch_member(guild.owner_id)
        if owner is not None and roles["Owner"] not in owner.roles:
            await owner.add_roles(roles["Owner"], reason="Auto setup")
            print("[+] Owner role assigned to the server owner")
    except Exception:
        pass

    print("\n=== CHANNELS ===")
    await remove_default_channels(guild)
    await ensure_verify(guild, roles)

    for cat_name, chans in PUBLIC_STRUCTURE:
        cat = await ensure_category(guild, cat_name, content_category_overwrites(guild, roles))
        for ch_name, mode in chans:
            await ensure_text_channel(guild, ch_name, cat, public_overwrites(guild, mode, roles))

    voice_cat = await ensure_category(guild, VOICE_CATEGORY[0], content_category_overwrites(guild, roles))
    for vc_name in VOICE_CATEGORY[1]:
        await ensure_voice_channel(guild, vc_name, voice_cat)

    staff_cat = await ensure_category(guild, STAFF_CATEGORY[0], staff_overwrites(guild, roles))
    staff_ow = staff_overwrites(guild, roles)
    for ch_name in STAFF_CATEGORY[1]:
        await ensure_text_channel(guild, ch_name, staff_cat, overwrites=staff_ow)

    await ensure_category(guild, TICKET_CATEGORY, staff_overwrites(guild, roles))
    await ensure_panel(guild)
    await ensure_rules(guild)
    await ensure_store_message(guild)
    await ensure_vouch_panel(guild)
    await ensure_giveaway_panel(guild)
    await ensure_giveaway_teaser(guild)
    await ensure_role_panel(guild)

    try:
        await guild.edit(
            verification_level=discord.VerificationLevel.medium,
            explicit_content_filter=discord.ContentFilter.all_members,
        )
        print("\n[+] server verification settings updated")
    except discord.Forbidden:
        print("\n[!] couldn't update server settings")


@client.event
async def on_ready():
    global _ready_done, _health_task, _giveaways_restored
    print(f"Logged in as {client.user} (ID: {client.user.id})")
    if _health_task is None and os.environ.get("PORT"):
        _health_task = asyncio.create_task(start_health_server())
    client.add_view(TicketPanelView())
    client.add_view(TicketActionView())
    client.add_view(VerifyView())
    client.add_view(VouchPanelView())
    client.add_view(GiveawayPanelView())
    client.add_view(get_role_panel_view())
    if not _giveaways_restored:
        _giveaways_restored = True
        restore_giveaways()
    if _ready_done:
        return
    guild = client.get_guild(GUILD_ID)
    if guild is None:
        print("[!] Server not found. Check GUILD_ID and that the bot is on the server.")
        return
    _ready_done = True
    await setup(guild)
    print("\n[+] Done! Bot stays online for tickets. Don't kick it while you want the ticket system.")
    print("    Keep this window open (or host the bot) so the buttons keep working.")


@client.event
async def on_message(message):
    if message.guild is None or message.guild.id != GUILD_ID:
        return
    if message.author.bot:
        return
    author = message.author
    perms = getattr(author, "guild_permissions", None)
    if perms is not None and perms.administrator:
        return
    if message.guild.owner_id == author.id:
        return
    role_names = {role.name for role in getattr(author, "roles", [])}
    if role_names & set(CONTENT_ROLES):
        return
    parent = message.channel.category
    if message.channel.name == VERIFY_CHANNEL or (parent is not None and parent.name == VERIFY_CATEGORY):
        return
    try:
        await message.delete()
    except discord.HTTPException:
        pass
    try:
        await author.send(f"Please use the **{VERIFY_CHANNEL}** channel on **{message.guild.name}** and click Verify to unlock the server.")
    except discord.HTTPException:
        pass


if __name__ == "__main__":
    if BOT_TOKEN.startswith("PUNE") or not GUILD_ID:
        print("Set DISCORD_TOKEN and GUILD_ID (environment variables or directly in script).")
    else:
        client.run(BOT_TOKEN)
