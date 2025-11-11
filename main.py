import tkinter as tk, json, os, cohere
from tkinter import scrolledtext, messagebox

##### Arquivos #####

HISTORY_FILE = "chat_history.json"

##### Funções #####

def carregar_historico():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def salvar_historico():
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(historico, f, ensure_ascii=False, indent=2)

def limpar_historico():
    global historico
    if messagebox.askyesno("Limpar histórico", "Tem certeza que deseja apagar todas as mensagens?"):
        historico = []
        if os.path.exists(HISTORY_FILE):
            os.remove(HISTORY_FILE)
        chat_box.delete(1.0, tk.END)
        chat_box.insert(tk.END, "Histórico apagado.\n", "bot")

def enviar_para_ia(prompt):
    API_KEY = "j5jjAYn0OlGmuoGwbU6MZFNqnJKAZZZRQ2xnWIau"  # Chave API aqui!
    co = cohere.Client(API_KEY)

    try:
        resposta = co.chat(
            model="command-a-03-2025",
            message=prompt,
            chat_history=[
                {"role": "USER", "message": msg["content"]}
                if msg["role"] == "user" else
                {"role": "CHATBOT", "message": msg["content"]}
                for msg in historico
            ]
        )
        return resposta.text.strip()
    except Exception as e:
        return f"[Erro na API] {e}"

def enviar_mensagem(event=None):
    user_input = entrada.get().strip()
    if not user_input:
        return

    # Mostrar mensagem do usuário
    chat_box.insert(tk.END, f"Você: {user_input}\n", "user")
    chat_box.see(tk.END)

    # Salvar histórico
    historico.append({"role": "user", "content": user_input})
    salvar_historico()
    entrada.delete(0, tk.END)

    # Resposta da IA
    chat_box.insert(tk.END, "Bot: ... pensando ...\n", "bot")
    chat_box.see(tk.END)
    janela.update_idletasks()

    resposta = enviar_para_ia(user_input)

    # Substituir “pensando” pela resposta
    chat_box.delete("end-2l", "end-1l")
    chat_box.insert(tk.END, f"Bot: {resposta}\n\n", "bot")
    chat_box.see(tk.END)

    # Salvar histórico
    historico.append({"role": "assistant", "content": resposta})
    salvar_historico()

##### Interface Gráfica #####

janela = tk.Tk()
janela.title("Chat com IA (Cohere)")
janela.geometry("650x550")

chat_box = scrolledtext.ScrolledText(janela, wrap=tk.WORD, font=("Consolas", 11))
chat_box.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

chat_box.tag_config("user", foreground="#00AFCA")
chat_box.tag_config("bot", foreground="#45A600")

entrada = tk.Entry(janela, font=("Consolas", 12))
entrada.pack(padx=10, pady=5, fill=tk.X)
entrada.bind("<Return>", enviar_mensagem)

frame_botoes = tk.Frame(janela)
frame_botoes.pack(pady=5)

botao_enviar = tk.Button(frame_botoes, text="Enviar", command=enviar_mensagem, font=("Arial", 10, "bold"))
botao_enviar.pack(side=tk.LEFT, padx=5)

botao_limpar = tk.Button(frame_botoes, text="🧹 Limpar histórico", command=limpar_historico, font=("Arial", 10, "bold"), fg="red")
botao_limpar.pack(side=tk.LEFT, padx=5)

historico = carregar_historico()
for msg in historico:
    nome = "Você" if msg["role"] == "user" else "Bot"
    tag = "user" if msg["role"] == "user" else "bot"
    chat_box.insert(tk.END, f"{nome}: {msg['content']}\n", tag)
chat_box.insert(tk.END, "\n")
chat_box.see(tk.END)

janela.mainloop()