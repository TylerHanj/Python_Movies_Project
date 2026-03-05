import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
import requests

DB_FILE = "movies2.db"

current_user = None

auth = tk.Tk()
auth.title("Authorisation")

login = tk.Entry(auth)
login.pack()
passwd = tk.Entry(auth)
passwd.pack()

def log_in():
    global current_user
    with sqlite3.connect(DB_FILE) as conn:
        user = login.get()
        password = passwd.get()
        if not user or not password:
            messagebox.showerror("Error", "Please enter username and password")
            return
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM users WHERE username = ?", (user,))
        existing_user = cursor.fetchone()
        
        if existing_user:
            if existing_user[2] == password:
                current_user = user
                messagebox.showinfo("Success", f"Welcome back, {user}!")
                auth.destroy()
            else:
                messagebox.showerror("Error", "Incorrect password")
        else:
            try:
                cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (user, password))
                conn.commit()
                current_user = user
                messagebox.showinfo("Success", "Registration successful!")
                auth.destroy()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Username already exists")

auth_button = tk.Button(auth, text="log in", command = log_in)
auth_button.pack()


# -----------------------------------------------------------------------------------------


auth.mainloop()

app = tk.Tk()
app.title("Movie list")
app.geometry("400x600")
icon = tk.PhotoImage(master = app, file = "icon2.png")
image_label = tk.Label(app, image=icon)
image_label.pack()

def load_movies():
    movie_list.delete(0, tk.END)
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, status, rating FROM movies WHERE users_name = ?", (current_user,))
        for _id, title, status, rating in cursor.fetchall():
            mark = "watched" if status else "unwatched"
            display = f"{title} | {mark}"
            if rating is not None:
                display = f"{title} | {rating} | {mark}"
            movie_list.insert(tk.END, display)

def add_movie():
    enter = movie_entry.get().strip()
    if not enter:
        messagebox.showwarning("Error", "Write the title of the movie.")
        return
    key = "28df050e"
    url = f"http://www.omdbapi.com/?t={enter}&apikey={key}"
    response = requests.get(url)
    data = response.json()
    title = data.get("Title")
    rating = data.get("imdbRating")
    if title:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO movies (users_name, title, rating, status) VALUES (?, ?, ?, ?)",
                (current_user, title, rating, 0)
            )
            conn.commit()
        load_movies()
        movie_entry.delete(0, tk.END)
    else:
        messagebox.showwarning("Error", "Movie not found on OMDb.")

def toggle_movie():
    selection = movie_list.curselection()
    if selection:
        index = selection[0]
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, status FROM movies WHERE users_name = ?", (current_user,))
            movies = cursor.fetchall()
            if index < len(movies):
                id, status = movies[index]
                status = 1 - status
                cursor.execute("UPDATE movies SET status = ? WHERE id = ?", (status, id))
                conn.commit()
        load_movies()
    else:
        messagebox.showerror("Error", "choose a movie")

def delete_movie():
    selection = movie_list.curselection()
    if selection:
        index = selection[0]
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM movies WHERE users_name = ?", (current_user,))
            movies = cursor.fetchall()
            if index < len(movies):
                movie_id = movies[index][0]
                cursor.execute("DELETE FROM movies WHERE id = ?", (movie_id,))
                conn.commit()
        load_movies()
    else:
        messagebox.showerror("Error", "choose a movie")

def show_more():
    selection = movie_list.curselection()
    if selection:
        index = selection[0]
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT title FROM movies WHERE users_name = ?", (current_user,))
            movies = cursor.fetchall()
            if index < len(movies):
                title = movies[index][0]
                key = "28df050e"
                url = f"http://www.omdbapi.com/?t={title}&apikey={key}"
                response = requests.get(url)
                secondary_window = tk.Toplevel()
                secondary_window.title("Secondary Window")
                label = tk.Label(secondary_window, text=response.json()["Title"])
                label.pack()
                string2 = response.json()["Year"] 
                string3 = response.json()["Genre"]
                string4 = response.json()["imdbRating"]
                string5 = response.json()["Plot"]
                string6 = response.json()["Director"]
                string7 = response.json()["Country"]
                label2 = tk.Label(secondary_window, text=f"Year: {string2} \nGenre: {string3} \nRating: {string4} \nDirector: {string6} \nCountry: {string7} \nPlot: {string5}")
                label2.pack()
    else:
        messagebox.showwarning("Warning!", "Please choose a movie")

movie_entry = tk.Entry(app)
movie_entry.pack()

add_button = ttk.Button(app, text="add a movie", command = add_movie)
add_button.pack()

show_button = ttk.Button(app, text="show more", command = show_more)
show_button.pack()

toggle_button = ttk.Button(app, text="toggle", command= toggle_movie)
toggle_button.pack()

delete_button = ttk.Button(app, text= "delete", command = delete_movie)
delete_button.pack()

movie_list = tk.Listbox(app)
movie_list.pack(fill=tk.BOTH,expand=True)

load_movies()

app.mainloop()