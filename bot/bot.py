import os
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters

# Token desde variable de entorno (Railway)
TOKEN = os.getenv("BOT_TOKEN")

POKEAPI_BASE = "https://pokeapi.co/api/v2"

# ---------------- FUNCIONES ---------------- #

def traducir_tipo(tipo):
    tipos = {
        "normal": "Normal",
        "fire": "Fuego",
        "water": "Agua",
        "electric": "Eléctrico",
        "grass": "Planta",
        "ice": "Hielo",
        "fighting": "Lucha",
        "poison": "Veneno",
        "ground": "Tierra",
        "flying": "Volador",
        "psychic": "Psíquico",
        "bug": "Bicho",
        "rock": "Roca",
        "ghost": "Fantasma",
        "dark": "Siniestro",
        "dragon": "Dragón",
        "steel": "Acero",
        "fairy": "Hada"
    }
    return tipos.get(tipo, tipo)

def obtener_descripcion_y_curiosidad(pokemon_id):
    url = f"{POKEAPI_BASE}/pokemon-species/{pokemon_id}"
    data = requests.get(url).json()

    descripcion = "Descripción no disponible."
    curiosidad = "Sin curiosidad registrada."

    # Descripción en español
    for entry in data["flavor_text_entries"]:
        if entry["language"]["name"] == "es":
            descripcion = entry["flavor_text"].replace("\n", " ").replace("\f", " ")
            break

    # Curiosidad (género / hábitat / forma)
    if data["habitat"]:
        curiosidad = f"Habita principalmente en zonas de tipo **{data['habitat']['name']}**."

    return descripcion, curiosidad

# ---------------- BOT ---------------- #

async def responder_pokemon(update: Update, context: ContextTypes.DEFAULT_TYPE):
    nombre = update.message.text.lower().strip()

    url = f"{POKEAPI_BASE}/pokemon/{nombre}"
    response = requests.get(url)

    if response.status_code != 200:
        await update.message.reply_text("❌ Pokémon no encontrado. Escribe el nombre correctamente.")
        return

    data = response.json()

    nombre_pokemon = data["name"].capitalize()
    pokemon_id = data["id"]
    peso = data["weight"] / 10
    altura = data["height"] / 10
    tipos = ", ".join([traducir_tipo(t["type"]["name"]) for t in data["types"]])
    imagen = data["sprites"]["other"]["official-artwork"]["front_default"]

    descripcion, curiosidad = obtener_descripcion_y_curiosidad(pokemon_id)

    mensaje = (
        f"🃏 **{nombre_pokemon}**\n\n"
        f"📖 **Descripción Pokédex:**\n{descripcion}\n\n"
        f"✨ **Curiosidad:**\n{curiosidad}\n\n"
        f"📊 **Datos:**\n"
        f"• 🧬 Tipo: {tipos}\n"
        f"• 📏 Altura: {altura} m\n"
        f"• ⚖️ Peso: {peso} kg"
    )

    await update.message.reply_photo(
        photo=imagen,
        caption=mensaje,
        parse_mode="Markdown"
    )

# ---------------- MAIN ---------------- #

def main():
    print("🟢 Bot Pokedex en ejecución...")
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, responder_pokemon))
    app.run_polling()

if __name__ == "__main__":
    main()
