import discord
from discord.ext import commands

from config import TOKEN
import database
import asyncio

# Discord yetkileri
intents = discord.Intents.default()
intents.message_content = True


# Bot oluşturma
bot = commands.Bot(
    command_prefix="!",
    intents=intents
)


@bot.event
async def on_ready():
    print(f"Bot aktif: {bot.user}")


# Botu başlatma

   




@bot.command(name="add")
async def add_project_command(ctx, *, details: str = ""):

    # Proje bilgilerinin özel kalması için DM kontrolü
    if ctx.guild is not None:
        await ctx.reply(
            "Bu komutu gizlilik için botun özel mesajlarında kullan."
        )
        return

    # Girilen bilgileri ayır
    fields = [field.strip() for field in details.split("|", 5)]

    if len(fields) != 6:
        await ctx.reply(
            "Eksik bilgi! Komut kullanımını kontrol et."
        )
        return

    name, description, category, language, status, github_url = fields

    if not all([name, description, category, language, status]):
        await ctx.reply("Zorunlu alanlar boş bırakılamaz.")
        return

    # Veritabanına kaydet
    project_id = database.add_project(
        str(ctx.author.id),
        name,
        description,
        category,
        language,
        status,
        github_url or None
    )

    await ctx.reply(
        f"Projen başarıyla kaydedildi! Proje ID: {project_id}"
    )





@bot.command(name="projects")
async def projects_command(ctx):

    # Özel mesaj kontrolü
    if ctx.guild is not None:
        await ctx.reply(
            "Bu komutu gizlilik için botun özel mesajlarında kullan."
        )
        return

    # Kullanıcının projelerini getir
    projects = database.get_projects(str(ctx.author.id))

    if not projects:
        await ctx.reply("Henüz kayıtlı bir projen bulunmuyor.")
        return

    # Discord Embed oluştur
    embed = discord.Embed(
        title="Proje Portföyüm",
        description="Kayıtlı projelerin:",
        color=discord.Color.blue()
    )

    # İlk 25 projeyi listele
    for project in projects[:25]:
        embed.add_field(
            name=f"{project[2]} (ID: {project[0]})",
            value=(
                f"**Kategori:** {project[4] or 'Belirtilmedi'}\n"
                f"**Dil:** {project[5] or 'Belirtilmedi'}\n"
                f"**Durum:** {project[6] or 'Belirtilmedi'}"
            ),
            inline=False
        )

    if len(projects) > 25:
        embed.set_footer(text="İlk 25 proje gösteriliyor.")

    await ctx.reply(embed=embed)





@bot.command(name="project")
async def project_command(ctx, project_id: str = None):

    if ctx.guild is not None:
        await ctx.reply(
            "Bu komutu gizlilik için botun özel mesajlarında kullan."
        )
        return

    if project_id is None or not project_id.isdigit():
        await ctx.reply("Kullanım: !project PROJE_ID")
        return

    project = database.get_project(
        str(ctx.author.id),
        int(project_id)
    )

    if project is None:
        await ctx.reply("Bu proje bulunamadı veya sana ait değil.")
        return

    embed = discord.Embed(
        title=project[2],
        description=project[3] or "Açıklama belirtilmedi.",
        color=discord.Color.blue()
    )

    embed.add_field(name="Proje ID", value=project[0])
    embed.add_field(name="Kategori", value=project[4] or "Belirtilmedi")
    embed.add_field(name="Programlama dili", value=project[5] or "Belirtilmedi")
    embed.add_field(name="Durum", value=project[6] or "Belirtilmedi")

    embed.add_field(
        name="GitHub",
        value=project[7] or "Bağlantı bulunmuyor.",
        inline=False
    )

    embed.add_field(
        name="Oluşturulma tarihi",
        value=project[8],
        inline=False
    )

    await ctx.reply(embed=embed)


@bot.command(name="delete")
async def delete_project_command(ctx, project_id: str = None):

    if ctx.guild is not None:
        await ctx.reply(
            "Bu komutu gizlilik için botun özel mesajlarında kullan."
        )
        return

    if project_id is None or not project_id.isdigit():
        await ctx.reply("Kullanım: !delete PROJE_ID")
        return

    owner_id = str(ctx.author.id)
    project_id = int(project_id)

    project = database.get_project(owner_id, project_id)

    if project is None:
        await ctx.reply("Bu proje bulunamadı veya sana ait değil.")
        return

    await ctx.reply(
        f"**{project[2]}** projesini silmek istediğine emin misin?\n"
        "Onaylamak için `evet`, iptal etmek için `iptal` yaz. "
        "30 saniyen var."
    )

    def check(message):
        return (
            message.author.id == ctx.author.id
            and message.channel.id == ctx.channel.id
            and message.content.lower() in ["evet", "iptal"]
        )

    try:
        confirmation = await bot.wait_for(
            "message",
            check=check,
            timeout=30.0
        )

    except asyncio.TimeoutError:
        await ctx.reply("Süre doldu. Silme işlemi iptal edildi.")
        return

    if confirmation.content.lower() == "iptal":
        await ctx.reply("Silme işlemi iptal edildi.")
        return

    deleted = database.delete_project(owner_id, project_id)

    if deleted:
        await ctx.reply("Proje başarıyla silindi!")
    else:
        await ctx.reply("Proje silinemedi. Tekrar kontrol et.")

@bot.command(name="edit")
async def edit_project_command(ctx, *, details: str = ""):

    if ctx.guild is not None:
        await ctx.reply(
            "Bu komutu gizlilik için botun özel mesajlarında kullan."
        )
        return

    fields = [field.strip() for field in details.split("|", 6)]

    if len(fields) != 7:
        await ctx.reply(
            "Kullanım: !edit ID | İsim | Açıklama | "
            "Kategori | Dil | Durum | GitHub"
        )
        return

    if not fields[0].isdigit():
        await ctx.reply("Geçerli bir proje ID'si girmelisin.")
        return

    project_id = int(fields[0])

    name, description, category, language, status, github_url = fields[1:]

    if not name:
        await ctx.reply("Proje adı boş bırakılamaz.")
        return

    owner_id = str(ctx.author.id)

    # Projenin kullanıcıya ait olduğunu kontrol et
    project = database.get_project(owner_id, project_id)

    if project is None:
        await ctx.reply("Proje bulunamadı veya sana ait değil.")
        return

    # Projeyi güncelle
    updated = database.update_project(
        owner_id,
        project_id,
        name,
        description,
        category,
        language,
        status,
        github_url or None
    )

    if updated:
        await ctx.reply(
            f"**{name}** projesi başarıyla güncellendi!"
        )
    else:
        await ctx.reply("Proje güncellenemedi.")



if __name__ == "__main__":

    if not TOKEN:
        raise ValueError("Discord tokeni bulunamadı!")

    database.initialize_database()

    bot.run(TOKEN)