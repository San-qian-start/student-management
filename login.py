import tkinter as tk
from tkinter import messagebox
import json
import os
import interface
from datetime import date

class WindowManager:
    """窗口管理器，确保只有一个主窗口"""
    _current_window = None

    @classmethod
    def close_current_window(cls):
        """关闭当前窗口"""
        if cls._current_window and cls._current_window.winfo_exists():
            cls._current_window.destroy()
        cls._current_window = None

    @classmethod
    def set_current_window(cls, window):
        """设置当前窗口"""
        cls.close_current_window()
        cls._current_window = window

    @classmethod
    def get_current_window(cls):
        """获取当前窗口"""
        return cls._current_window
class LoginSystem:
    def __init__(self):
        self.users_file = "users/users.json"
        self.users_file_mess ="users/users_message.json"
        self.load_users()
        self.load_users_message()
        self.window = tk.Tk()
        self.window.title("登录系统")
        self.window.geometry("600x400")

        self.create_login_widgets()
        WindowManager.set_current_window(self.window)
    def load_users(self):
        """加载用户数据"""
        if os.path.exists(self.users_file):
            with open(self.users_file, 'r') as f:
                self.users = json.load(f)
        else:
            self.users = {}

    def load_users_message(self):
        """加载用户数据"""
        if os.path.exists(self.users_file_mess):
            with open(self.users_file_mess, 'r') as f:

                self.users_message = json.load(f)
        else:
            self.users_message = []


    def save_users(self):
        """保存用户数据"""
        with open(self.users_file, 'w') as f:
            json.dump(self.users, f,indent=2)


    def save_users_message(self):
        """以元组列表形式保存用户数据"""
        # 示例数据格式：[(user1, message1, timestamp1), (user2, message2, timestamp2)]
        with open(self.users_file_mess, 'w') as f:

            json.dump(self.users_message,f,indent=2)  # self.users_messages 是元组列表

    def create_login_widgets(self):
        """创建登录界面组件"""
        # 清除现有组件
        for widget in self.window.winfo_children():
            widget.destroy()

        # 标题
        tk.Label(self.window, text="用户登录", font=("Arial", 16)).pack(pady=20)

        # 用户名
        tk.Label(self.window, text="学号:").pack()
        self.username_entry = tk.Entry(self.window)
        self.username_entry.pack(pady=5)

        # 密码
        tk.Label(self.window, text="密码:").pack()
        self.password_entry = tk.Entry(self.window, show="*")
        self.password_entry.pack(pady=5)

        # 按钮框架
        button_frame = tk.Frame(self.window)
        button_frame.pack(pady=20)

        # 登录按钮
        tk.Button(button_frame, text="登录", command=self.login).grid(row=0, column=0, padx=10)

        # 注册按钮
        tk.Button(button_frame, text="注册", command=self.create_register_widgets).grid(row=0, column=1, padx=10)

    def create_register_widgets(self):
        """创建注册界面组件"""
        # 清除现有组件
        for widget in self.window.winfo_children():
            widget.destroy()

        # 标题
        tk.Label(self.window, text="用户注册", font=("Arial", 16)).pack(pady=20)

        # 用户名
        tk.Label(self.window, text="姓名:").pack()
        self.reg_name_entry = tk.Entry(self.window)
        self.reg_name_entry.pack(pady=5)

        tk.Label(self.window, text="学号:").pack()
        self.reg_username_entry = tk.Entry(self.window)
        self.reg_username_entry.pack(pady=5)

        # 密码
        tk.Label(self.window, text="密码:").pack()
        self.reg_password_entry = tk.Entry(self.window, show="*")
        self.reg_password_entry.pack(pady=5)

        # 确认密码
        tk.Label(self.window, text="确认密码:").pack()
        self.reg_confirm_entry = tk.Entry(self.window, show="*")
        self.reg_confirm_entry.pack(pady=5)

        # 按钮框架
        button_frame = tk.Frame(self.window)
        button_frame.pack(pady=20)

        # 注册按钮
        tk.Button(button_frame, text="确认注册", command=self.register).grid(row=0, column=0, padx=10)

        # 返回按钮
        tk.Button(button_frame, text="返回登录", command=self.create_login_widgets).grid(row=0, column=1, padx=10)

    def login(self):
        """处理登录"""
        username = self.username_entry.get()
        password = self.password_entry.get()
        if not username or not password:
            messagebox.showerror("错误", "请输入用户名和密码")
            return

        if username in self.users and self.users[username] == password:
            messagebox.showinfo("成功", f"欢迎回来，{username}！")
            # 这里可以跳转到主应用程序界面

            WindowManager.close_current_window()
            interface.MainSystem(f"{username}")

        else:
            messagebox.showerror("错误", "用户名或密码不正确")

    def register(self):
        """处理注册"""
        username = self.reg_username_entry.get()
        password = self.reg_password_entry.get()
        confirm = self.reg_confirm_entry.get()
        name = self.reg_name_entry.get()
        if not username or not password or not confirm:
            messagebox.showerror("错误", "请填写所有字段")
            return

        if password != confirm:
            messagebox.showerror("错误", "两次输入的密码不一致")
            return

        if username in self.users:
            messagebox.showerror("错误", "用户名已存在")
            return

        # 添加新用户
        self.users[username] = password
        self.save_users()
        self.load_users_message()
        self.users_message.append((f"{username}", f"{name}", "无","无",f"{date.today()}", "用户", "无"))
        self.save_users_message()
        messagebox.showinfo("成功", "注册成功，请登录")
        self.create_login_widgets()

    def run(self):
        """运行应用程序"""
        self.window.mainloop()


# 创建并运行应用程序
if __name__ == "__main__":
    app = LoginSystem()
    app.run()
