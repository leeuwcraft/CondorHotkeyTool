import customtkinter as ctk

app = ctk.CTk()

def on_key(event):
    print("Key pressed:", event.keysym)
    print("Key code:", event.keycode)

# Listen globally in the app window
app.bind("<Key>", on_key)

app.geometry("400x200")
app.mainloop()