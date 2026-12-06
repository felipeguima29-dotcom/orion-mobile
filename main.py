import flet as ft
import os
import json
from google import genai
from google.genai import types

NOME = "Orion Móbile"
CRIADOR = "Felipe"

API_KEY = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

def main(page: ft.Page):
    page.title = NOME
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0a0a0a"
    page.padding = 20

    comandos_salvos = page.client_storage.get("comandos_mobile") or {}
    COMANDOS = {
        "bom dia": "Bom dia, senhor. Aqui é o Orion Móbile, pronto pra rua.",
        "quem te criou": f"Fui criado por você, {CRIADOR}, pra te acompanhar fora de casa.",
        "quem é você": f"Eu sou o {NOME}, a versão de rua do Orion do PC.",
        **comandos_salvos
    }

    # AUDIO - PRECISA ESTAR NO OVERLAY PRA TOCAR NO IPHONE
    audio_voz = ft.Audio(src="", autoplay=False)
    page.overlay.append(audio_voz)

    orbe = ft.Container(
        width=140, height=140,
        bgcolor="#0ea5e9",
        border_radius=100,
        alignment=ft.alignment.center,
        content=ft.Text("MÓBILE", color="white", weight="bold", size=18),
        shadow=ft.BoxShadow(blur_radius=30, color="#0ea5e9")
    )

    resposta = ft.Text(
        "Orion Móbile pronto, senhor. O que precisa na rua?",
        size=17, color="white", text_align=ft.TextAlign.CENTER
    )

    entrada = ft.TextField(
        hint_text="Digite ou use o microfone do teclado...",
        expand=True, border_color="#0ea5e9", border_radius=20
    )

    def falar(texto):
        resposta.value = texto
        page.update()
        # FALA DE VERDADE USANDO A VOZ DO PRÓPRIO IPHONE
        try:
            texto_js = json.dumps(texto)
            page.run_javascript(f"""
                try {{
                    speechSynthesis.cancel();
                    var msg = new SpeechSynthesisUtterance({texto_js});
                    msg.lang = 'pt-BR';
                    msg.rate = 1.0;
                    msg.pitch = 1.0;
                    speechSynthesis.speak(msg);
                }} catch(e) {{}}
            """)
        except:
            pass

    def salvar_comando(palavra, resp):
        if not palavra or not resp:
            return
        COMANDOS[palavra.lower()] = resp
        page.client_storage.set("comandos_mobile", {k:v for k,v in COMANDOS.items() if k not in ["bom dia","quem te criou","quem é você"]})
        falar(f"Salvo, senhor. Agora se você falar '{palavra}' eu respondo isso.")

    def executar(e=None, texto_forcado=None):
        comando = (texto_forcado or entrada.value or "").lower().strip()
        if not comando:
            return
        entrada.value = ""
        page.update()

        for palavra, resp in COMANDOS.items():
            if palavra in comando:
                falar(resp)
                return

        falar("Pensando...")
        if not client:
            falar("Falta a chave da API no Render, senhor.")
            return
        try:
            r = client.models.generate_content(
                model="gemini-1.5-flash",
                contents=comando,
                config=types.GenerateContentConfig(
                    system_instruction=f"Você é o {NOME}, versão móvel do Orion, criado pelo {CRIADOR}. Você acompanha ele fora de casa o dia inteiro. Responda em português do Brasil, frases curtas, direto, sem markdown, sem emoji."
                )
            )
            falar(r.text)
        except Exception as ex:
            falar(f"Erro: {ex}")

    def ouvir(e):
        falar("Aperta o microfone do teclado e fala, senhor. Estou te ouvindo.")
        entrada.focus()

    campo_palavra = ft.TextField(hint_text="Quando eu falar... ex: me lembra", border_color="#0ea5e9")
    campo_resposta = ft.TextField(hint_text="Eu respondo... ex: Pode deixar", border_color="#0ea5e9")

    def abrir_add(e):
        page.open(ft.BottomSheet(
            ft.Container(
                content=ft.Column([
                    ft.Text("Novo Comando do Móbile", weight="bold", size=18),
                    campo_palavra, campo_resposta,
                    ft.ElevatedButton("SALVAR", bgcolor="#0ea5e9", color="white",
                        on_click=lambda _: (salvar_comando(campo_palavra.value, campo_resposta.value), page.close(page.overlay[-1]))),
                ]), padding=20
            )
        ))

    page.add(
        ft.Column([
            ft.Container(height=25),
            orbe,
            ft.Text(NOME, size=22, weight="bold", color="#0ea5e9"),
            ft.Container(height=10),
            resposta,
            ft.Container(height=20),
            ft.Row([entrada, 
                    ft.IconButton(ft.Icons.MIC, on_click=ouvir, icon_color="#0ea5e9", icon_size=28),
                    ft.IconButton(ft.Icons.SEND, on_click=executar, icon_color="#0ea5e9")]),
            ft.Container(height=10),
            ft.ElevatedButton("＋ ADICIONAR COMANDO NOVO", on_click=abrir_add, bgcolor="#1f2937", color="white", width=400),
            ft.Text("Orion do PC fica em casa. Eu vou com você pra rua.", size=12, color="grey", text_align=ft.TextAlign.CENTER),
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    )

ft.app(target=main, view=ft.AppView.WEB_BROWSER, port=int(os.environ.get("PORT", 8080)), host="0.0.0.0")
