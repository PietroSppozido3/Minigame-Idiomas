# 🎤 SPEAK & WIN — Di en otro idioma la palabra que ves en español
import random
import time
import sounddevice as sd
import scipy.io.wavfile as wav
import speech_recognition as sr
from googletrans import Translator

sample_rate = 44100  # Calidad de audio (44100 "pedacitos de audio por segundo")
translator = Translator()

IDIOMAS = {
    "1": {"nombre": "Inglés", "bandera": "🇬🇧", "codigo": "en", "voz": "en-US"},
    "2": {"nombre": "Francés", "bandera": "🇫🇷", "codigo": "fr", "voz": "fr-FR"},
    "3": {"nombre": "Italiano", "bandera": "🇮🇹", "codigo": "it", "voz": "it-IT"},
    "4": {"nombre": "Alemán", "bandera": "🇩🇪", "codigo": "de", "voz": "de-DE"},
    "5": {"nombre": "Portugués", "bandera": "🇧🇷", "codigo": "pt", "voz": "pt-BR"},
}

NIVELES = {
    "1": {"nombre": "🟢 Fácil", "vidas": 5, "puntos": 10, "segundos": 3,
          "palabras": ["perro", "gato", "casa", "agua", "sol", "libro", "rojo", "manzana", "leche", "mesa"]},
    "2": {"nombre": "🟡 Medio", "vidas": 3, "puntos": 20, "segundos": 3,
          "palabras": ["ventana", "cocina", "montaña", "cuchara", "escuela", "caballo", "pájaro", "invierno"]},
    "3": {"nombre": "🔴 Difícil", "vidas": 2, "puntos": 30, "segundos": 4,
          "palabras": ["biblioteca", "zanahoria", "mariposa", "cumpleaños", "desayuno", "terremoto", "tijeras"]},
}


def grabar(segundos, voz):
    for n in ("3️⃣", "2️⃣", "1️⃣"):
        print(n, end=" ", flush=True)
        time.sleep(0.5)
    print(f"\n🔴 ¡Habla ahora! ({segundos} s)")
    recording = sd.rec(int(segundos * sample_rate), samplerate=sample_rate, channels=1, dtype="int16")
    sd.wait()
    wav.write("output.wav", sample_rate, recording)
    recognizer = sr.Recognizer()
    with sr.AudioFile("output.wav") as source:
        audio = recognizer.record(source)
    return recognizer.recognize_google(audio, language=voz).lower()


def jugar():
    print("\n🌍 Elige el idioma:")
    for clave, i in IDIOMAS.items():
        print(f"  {clave}) {i['bandera']} {i['nombre']}")
    opcion = input("👉 ")
    while opcion not in IDIOMAS:
        opcion = input("⚠️ Escribe un número del 1 al 5: ")
    idioma = IDIOMAS[opcion]

    print("\n🎚️ Elige la dificultad:")
    for clave, n in NIVELES.items():
        print(f"  {clave}) {n['nombre']} ➜ ❤️ {n['vidas']} vidas | ⭐ {n['puntos']} pts | ⏱️ {n['segundos']} s")
    opcion = input("👉 ")
    while opcion not in NIVELES:
        opcion = input("⚠️ Escribe 1, 2 o 3: ")
    nivel = NIVELES[opcion]

    vidas, puntos, racha, aciertos, pistas = nivel["vidas"], 0, 0, 0, 2
    palabras = nivel["palabras"][:]
    random.shuffle(palabras)

    for ronda, palabra in enumerate(palabras, start=1):
        traduccion = translator.translate(palabra, src="es", dest=idioma["codigo"]).text.lower()
        print(f"\n━━━ 📍 Ronda {ronda}/{len(palabras)} | {'❤️' * vidas} | ⭐ {puntos} | 🔥 {racha} ━━━")
        print(f"🇪🇸 ✨ {palabra.upper()} ✨ ➜ ¿Cómo se dice en {idioma['nombre']}? {idioma['bandera']}")

        inicio = time.time()
        accion = input("ENTER = 🎤 hablar | p = 💡 pista (-5 pts) | q = 🚪 salir: ").lower()
        if accion == "q":
            break
        if accion == "p" and pistas > 0:
            pistas -= 1
            puntos = max(0, puntos - 5)
            print(f"💡 Empieza por '{traduccion[0]}' y tiene {len(traduccion)} letras")
            input("ENTER = 🎤 hablar: ")

        try:
            dicho = grabar(nivel["segundos"], idioma["voz"])
            print(f"🗣️ Dijiste: {dicho}")
            if traduccion in dicho:
                racha += 1
                aciertos += 1
                ganados = nivel["puntos"] + (racha - 1) * 5    # 🔥 bonus por racha
                if time.time() - inicio < 8:                    # ⚡ bonus por rapidez
                    ganados += 5
                    print("⚡ ¡Rápido! +5")
                puntos += ganados
                print(f"✅ ¡Correcto! +{ganados} pts")
            else:
                racha = 0
                vidas -= 1
                print(f"❌ Incorrecto. Se dice: {idioma['bandera']} {traduccion} (-1 ❤️)")
        except sr.UnknownValueError:
            print("🔇 No te escuché. No pierdes vida.")
        except sr.RequestError as e:
            print(f"🌐 Error del servicio: {e}")

        if vidas == 0:
            print("\n💀 GAME OVER 💀 ¡Te quedaste sin vidas!")
            break
    else:
        print("\n🏆🎉 ¡Completaste todas las palabras! 🎉🏆")

    estrellas = "⭐⭐⭐" if aciertos >= 6 else "⭐⭐" if aciertos >= 4 else "⭐" if aciertos >= 1 else "😢"
    print(f"📊 Puntos: {puntos} | ✅ Aciertos: {aciertos} | Calificación: {estrellas}")
    return puntos


print("🎤🇪🇸➡️🌍  ¡Bienvenido a SPEAK & WIN!  🌍⬅️🇪🇸🎤")
print("📖 Verás una palabra en español 🇪🇸 y debes decirla en el idioma elegido 🇬🇧🇫🇷🇮🇹🇩🇪🇧🇷.")
print("   ✅ acierto = puntos | 🔥 racha = bonus | ⚡ rápido = bonus | ❌ fallo = -1 ❤️")
record = 0

while True:
    opcion = input("\n🏠 1) 🎮 Jugar   2) 🏆 Récord   3) 🚪 Salir\n👉 ")
    if opcion == "1":
        puntos = jugar()
        if puntos > record:
            record = puntos
            print("🎊 ¡NUEVO RÉCORD! 🎊")
    elif opcion == "2":
        print(f"🏆 Récord de esta sesión: {record} pts")
    elif opcion == "3":
        print("👋 ¡Hasta pronto! Keep practicing! 🌍")
        break
