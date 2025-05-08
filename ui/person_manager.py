import tkinter as tk
import ttkbootstrap as ttk
import json
import os

class PersonManager:
    def __init__(self, parent):
        self.window = ttk.Toplevel(parent)
        self.window.title("人员管理")
        self.window.geometry("600x400")
        self.setup_ui()
        self.load_persons()
        
    def setup_ui(self):
        # 创建工具栏
        self.toolbar = ttk.Frame(self.window)
        self.toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(
            self.toolbar,
            text="添加人员",
            style="success.TButton",
            command=self.add_person
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            self.toolbar,
            text="删除人员",
            style="danger.TButton",
            command=self.delete_person
        ).pack(side=tk.LEFT, padx=5)
        
        # 创建人员列表
        self.tree = ttk.Treeview(
            self.window,
            columns=("name", "info"),
            show="headings"
        )
        self.tree.heading("name", text="姓名")
        self.tree.heading("info", text="信息")
        self.tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
    def add_person(self):
        dialog = PersonDialog(self.window)
        self.window.wait_window(dialog.window)
        if dialog.result:
            self.tree.insert("", "end", values=(dialog.result["name"], dialog.result["info"]))
            self.save_persons()
            
    def delete_person(self):
        selected = self.tree.selection()
        if selected:
            for item in selected:
                self.tree.delete(item)
            self.save_persons()
            
    def load_persons(self):
        try:
            with open("data/persons.json", "r", encoding="utf-8") as f:
                persons = json.load(f)
                for person in persons:
                    self.tree.insert("", "end", values=(person["name"], person["info"]))
        except:
            pass
            
    def save_persons(self):
        persons = []
        for item in self.tree.get_children():
            values = self.tree.item(item)["values"]
            persons.append({
                "name": values[0],
                "info": values[1]
            })
        
        os.makedirs("data", exist_ok=True)
        with open("data/persons.json", "w", encoding="utf-8") as f:
            json.dump(persons, f, ensure_ascii=False, indent=2)

class PersonDialog:
    def __init__(self, parent):
        self.window = ttk.Toplevel(parent)
        self.window.title("添加人员")
        self.window.geometry("300x200")
        self.result = None
        self.setup_ui()
        
    def setup_ui(self):
        ttk.Label(self.window, text="姓名:").pack(padx=5, pady=5)
        self.name_entry = ttk.Entry(self.window)
        self.name_entry.pack(fill=tk.X, padx=5)
        
        ttk.Label(self.window, text="信息:").pack(padx=5, pady=5)
        self.info_entry = ttk.Entry(self.window)
        self.info_entry.pack(fill=tk.X, padx=5)
        
        ttk.Button(
            self.window,
            text="确定",
            style="primary.TButton",
            command=self.confirm
        ).pack(pady=20)
        
    def confirm(self):
        name = self.name_entry.get().strip()
        info = self.info_entry.get().strip()
        if name:
            self.result = {
                "name": name,
                "info": info
            }
            self.window.destroy()
