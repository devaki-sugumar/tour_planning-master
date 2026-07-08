from tkinter import *
from tkinter import scrolledtext
import aiml
from PIL import Image, ImageTk
import os

# ------------------- AIML Kernel ------------------- #
kernel = aiml.Kernel()

# Load AIML file
if os.path.exists("tour_brain.brn"):
    kernel.bootstrap(brainFile="tour_brain.brn")
else:
    kernel.bootstrap(learnFiles="aiml_files/tour.aiml", commands="LOAD AIML")
    kernel.saveBrain("tour_brain.brn")

# ------------------- GUI ------------------- #
root = Tk()
root.title("Tour Planner Chatbot")
root.geometry("600x600")

# Chat display area
chat_area = scrolledtext.ScrolledText(root, wrap=WORD, width=70, height=20, font=("Arial", 12))
chat_area.pack(padx=10, pady=10)
chat_area.config(state=DISABLED)

# Entry box
user_input = Entry(root, width=50, font=("Arial", 12))
user_input.pack(padx=10, pady=5, side=LEFT, expand=True, fill=X)

# Image label
img_label = Label(root)
img_label.pack(padx=10, pady=10)

# ------------------- Image Display Function ------------------- #
def display_image(destination):
    try:
        img_path = f"images/{destination.lower()}.jpg"
        img = Image.open(img_path)
        img = img.resize((400, 250), Image.ANTIALIAS)
        img_tk = ImageTk.PhotoImage(img)
        img_label.config(image=img_tk)
        img_label.image = img_tk  # Keep reference
    except:
        img_label.config(image="")
        img_label.image = None

# ------------------- Send Message Function ------------------- #
def send_message(event=None):
    msg = user_input.get().strip()
    if msg == "":
        return

    chat_area.config(state=NORMAL)
    chat_area.insert(END, f"You: {msg}\n")
    chat_area.config(state=DISABLED)
    chat_area.yview(END)

    response = kernel.respond(msg.upper())

    chat_area.config(state=NORMAL)
    chat_area.insert(END, f"Bot: {response}\n")
    chat_area.config(state=DISABLED)
    chat_area.yview(END)

    # Check for destination keywords to display image
    destinations = ["Goa", "Maldives", "Manali", "Shimla", "Delhi", "Mumbai"]
    for dest in destinations:
        if dest.upper() in msg.upper() or dest.upper() in response.upper():
            display_image(dest)
            break

    user_input.delete(0, END)

# Bind Enter key
user_input.bind("<Return>", send_message)

# Send button
send_btn = Button(root, text="Send", command=send_message)
send_btn.pack(padx=10, pady=5, side=RIGHT)

root.mainloop()
