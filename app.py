

import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog
import openai
import keyword
import re
import os
from dotenv import load_dotenv

# Load environment variables from .env (optional)
load_dotenv()

# Set your OpenRouter API key
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY") or "YOUR_OPENROUTER_API_KEY"
openai.api_key = OPENROUTER_API_KEY
openai.api_base = "https://openrouter.ai/api/v1"

# Folder to save generated code
DATA_FOLDER = "data"
if not os.path.exists(DATA_FOLDER):
    os.makedirs(DATA_FOLDER)

# Generate code using ChatCompletion
def generate_code(user_input):
    if not user_input:
        messagebox.showwarning("Input Error", "Please enter a coding task.")
        return

    prompt = f"Write Python code for: {user_input}\nInclude comments and explanation."

    try:
        response = openai.ChatCompletion.create(
            model="openai/gpt-4o",  # You can use other OpenRouter models
            messages=[
                {"role": "system", "content": "You are a helpful Python coding assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=500
        )
        code = response.choices[0].message.content.strip()
        add_message("bot", code)
    except Exception as e:
        messagebox.showerror("API Error", str(e))

# Refine code using ChatCompletion
def refine_code():
    current_code = get_last_bot_message()
    refinement = refine_text.get("1.0", tk.END).strip()
    if not current_code:
        messagebox.showwarning("Refine Error", "Generate code first!")
        return
    if not refinement:
        messagebox.showwarning("Refine Error", "Enter refinement instructions!")
        return

    prompt = f"Improve the following Python code as per instructions:\n{refinement}\nCode:\n{current_code}"

    try:
        response = openai.ChatCompletion.create(
            model="openai/gpt-4o",
            messages=[
                {"role": "system", "content": "You are a helpful Python coding assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=500
        )
        refined_code = response.choices[0].message.content.strip()
        add_message("bot", refined_code)
    except Exception as e:
        messagebox.showerror("API Error", str(e))

# Save code to file
def save_code():
    current_code = get_last_bot_message()
    if not current_code:
        messagebox.showwarning("Save Error", "No code to save!")
        return
    file_path = filedialog.asksaveasfilename(
        initialdir=DATA_FOLDER,
        defaultextension=".py",
        filetypes=[("Python Files", "*.py")]
    )
    if file_path:
        with open(file_path, "w") as f:
            f.write(current_code)
        messagebox.showinfo("Saved", f"Code saved to {file_path}")

# Helper to add message to chat display
def add_message(sender, message):
    chat_box.config(state=tk.NORMAL)
    if sender == "user":
        chat_box.insert(tk.END, f"You: {message}\n", "user")
    else:
        chat_box.insert(tk.END, f"Bot: {message}\n\n", "bot")
    chat_box.config(state=tk.DISABLED)
    chat_box.see(tk.END)

# Helper to get last bot message
def get_last_bot_message():
    chat_text = chat_box.get("1.0", tk.END).strip()
    messages = chat_text.split("\n")
    for line in reversed(messages):
        if line.startswith("Bot: "):
            return line[5:].strip()
    return ""

# ---------------------- GUI Setup ----------------------

root = tk.Tk()
root.title("AI Code Snippet Generator")
root.geometry("700x600")
root.configure(bg='#1a1a2e')  # Dark 3D theme background color

# Fonts and colors
title_font = ('Helvetica', 22, 'bold')
subtitle_font = ('Helvetica', 12)
label_font = ('Helvetica', 10, 'bold')
input_font = ('Helvetica', 10)
button_font = ('Helvetica', 11, 'bold')

# Main frame to hold results and form side by side
main_frame = tk.Frame(root, bg='#1a1a2e')
main_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=1400, height=500)

# Left frame for results display (wider)
results_frame = tk.Frame(main_frame, bg='#16213e', bd=2, relief=tk.RIDGE)
results_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(0, 5), pady=5)

results_label = tk.Label(results_frame, text="Results will display here...", font=label_font, bg='#16213e', fg='#bbbbbb')
results_label.pack(pady=(5, 5))

output_box = scrolledtext.ScrolledText(results_frame, font=('Consolas', 14), bg='#0f3460', fg='white', wrap=tk.WORD, relief=tk.FLAT, insertbackground='white')
output_box.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 10))

# Right frame for form inputs (narrower)
center_frame = tk.Frame(main_frame, bg='#16213e', bd=2, relief=tk.RIDGE, width=700)
center_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0), pady=5)

# Title and subtitle
title_label = tk.Label(center_frame, text="AI Code Snippet Generator", font=title_font, bg='#16213e', fg='#e94560')
title_label.pack(pady=(20, 5))

subtitle_label = tk.Label(center_frame, text="Generate Python code snippets using AI", font=subtitle_font, bg='#16213e', fg='#ffffff')
subtitle_label.pack(pady=(0, 20))



# Snippet Specifications label and text area
spec_label = tk.Label(center_frame, text="What should the code do? *", font=label_font, bg='#16213e', fg='white', anchor='w')
spec_label.pack(fill=tk.X, padx=20, pady=(0, 5))

spec_text = tk.Text(center_frame, height=4, font=input_font, bg='#0f3460', fg='white', wrap=tk.WORD, relief=tk.FLAT, insertbackground='white')
spec_text.pack(fill=tk.X, padx=20, pady=(0, 15))

# Refinement Code label and text area
refine_label = tk.Label(center_frame, text="Refinement Code", font=label_font, bg='#16213e', fg='white', anchor='w')
refine_label.pack(fill=tk.X, padx=20, pady=(0, 5))

refine_text = tk.Text(center_frame, height=3, font=input_font, bg='#0f3460', fg='white', wrap=tk.WORD, relief=tk.FLAT, insertbackground='white')
refine_text.pack(fill=tk.X, padx=20, pady=(0, 15))

# Buttons frame for Generate and Refine buttons side by side
buttons_frame = tk.Frame(center_frame, bg='#16213e')
buttons_frame.pack(pady=(0, 20))

def on_generate():
    specs = spec_text.get("1.0", tk.END).strip()
    if not specs:
        messagebox.showwarning("Input Error", "Please enter snippet specifications.")
        return
    prompt = f"Write Python code for: {specs}\nInclude comments and explanation."
    add_message("user", prompt)
    generate_code(prompt)

def on_refine():
    current_code = get_last_bot_message()
    refinement = refine_text.get("1.0", tk.END).strip()
    if not current_code:
        messagebox.showwarning("Refine Error", "Generate code first!")
        return
    if not refinement:
        messagebox.showwarning("Refine Error", "Enter refinement instructions!")
        return
    prompt = f"Improve the following Python code as per instructions:\n{refinement}\nCode:\n{current_code}"
    # Removed add_message("user", prompt) to prevent overwriting output box
    refine_code()

generate_button = tk.Button(buttons_frame, text="Generate", command=on_generate, font=button_font, bg='#e94560', fg='white', relief='flat', activebackground='#ff2e63', activeforeground='white', width=12)
generate_button.pack(side=tk.LEFT, padx=(0, 10))

refine_button = tk.Button(buttons_frame, text="Refine", command=on_refine, font=button_font, bg='#0f3460', fg='white', relief='flat', activebackground='#53354a', activeforeground='white', width=12)
refine_button.pack(side=tk.LEFT)

# Save button below form inputs
save_button = tk.Button(center_frame, text="Save Last Code", command=save_code, font=button_font, bg='#ff2e63', fg='white', relief='flat', activebackground='#e94560', activeforeground='white', width=20)
save_button.pack(pady=(0, 20))

# Override add_message to update output_box instead of chat_box
def add_message(sender, message):
    if sender == "bot":
        output_box.config(state=tk.NORMAL)
        output_box.delete("1.0", tk.END)
        output_box.insert(tk.END, message)
        output_box.config(state=tk.DISABLED)

def get_last_bot_message():
    return output_box.get("1.0", tk.END).strip()

root.mainloop()
