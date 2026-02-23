import json
import os
import shutil
import sys
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from datetime import date
from pathlib import Path
import cv2
import numpy as np
import xlsxwriter as xw
from PyQt5.QtWidgets import QApplication, QFileDialog
from tkinter import filedialog
import file_operation_core
from PIL import Image, ImageDraw, ImageFont
import model
import base64
class MainSystem:
    def __init__(self, username):
        self.username = username

        # 创建主窗口
        self.window = tk.Tk()  # 注意：这里应该使用 Tk() 而不是 Toplevel()
        self.window.title("人脸识别管理系统")
        self.window.geometry("1400x600")
        self.window.configure(bg="#f0f0f0")
        self.users_file = "users/users.json"
        self.users_file_mess = "users/users_message.json"
        self.users_file_search = "users/users_search.json"
        self.selected_files = []
        self.Model = model.FaceRecognitionSystem()
        self.register_folder = "users/face/known_faces"  # 已知人脸文件夹
        self.input_folder = "users/face/input"  # 待识别图片文件夹
        self.output_folder = "users/face/output"  # 输出文件夹
        self.building_num="1"



        self.file_op=file_operation_core.FileOperationCore()
        self.load_users_message()
        self.load_users_search()
        # 设置窗口关闭事件
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)

        # 创建主界面
        self.create_main_interface()

        # 启动主循环
        self.window.mainloop()

    def copy_single_file(self,source_file, destination_folder):
        """复制单个文件到目标文件夹"""
        try:
            source_path = Path(source_file)
            destination_path = Path(destination_folder) / source_path.name

            # 如果目标文件已存在，添加序号避免覆盖
            counter = 1
            original_destination = destination_path
            while destination_path.exists():
                stem = original_destination.stem
                suffix = original_destination.suffix
                destination_path = original_destination.parent / f"{stem}_{counter}{suffix}"
                counter += 1

            shutil.copy2(source_path, destination_path)
            print(f"已复制: {source_path.name} -> {destination_path}")
            return True

        except Exception as e:
            print(f"复制文件 {source_path.name} 时出错: {e}")
            return False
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

    def load_users_search(self):
        """加载用户数据"""
        if os.path.exists(self.users_file_search):
            with open(self.users_file_search, 'r') as f:

                self.users_search = json.load(f)
        else:
            self.users_search = []

    def save_users(self):
        """保存用户数据"""
        with open(self.users_file, 'w') as f:
            json.dump(self.users, f,indent=2)

    def save_users_message(self):
        """以元组列表形式保存用户数据"""
        # 示例数据格式：[(user1, message1, timestamp1), (user2, message2, timestamp2)]
        with open(self.users_file_mess, 'w') as f:

            json.dump(self.users_message,f,indent=2)  # self.users_messages 是元组列表

    def save_users_search(self):
        """以元组列表形式保存用户数据"""

        with open(self.users_file_search, 'w') as f:

            json.dump(self.users_search,f,indent=2)

    def on_closing(self):
        """处理窗口关闭事件"""
        if messagebox.askokcancel("退出", "确定要退出系统吗？"):
            self.window.destroy()

    def create_main_interface(self):
        # 顶部欢迎栏
        header_frame = tk.Frame(self.window, bg="#2c3e50", height=60)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        welcome_label = tk.Label(
            header_frame,
            text=f"欢迎, {self.username}",
            fg="white",
            bg="#2c3e50",
            font=("Arial", 14, "bold")
        )
        welcome_label.pack(side=tk.LEFT, padx=20)

        # 退出按钮
        logout_btn = tk.Button(
            header_frame,
            text="退出系统",
            command=self.logout,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 10)
        )
        logout_btn.pack(side=tk.RIGHT, padx=20)

        # 主内容区域
        main_frame = tk.Frame(self.window, bg="#ecf0f1")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # 左侧功能导航
        nav_frame = tk.Frame(main_frame, bg="#34495e", width=200)
        nav_frame.pack(side=tk.LEFT, fill=tk.Y)
        nav_frame.pack_propagate(False)

        # 功能按钮
        functions = [
            ("人脸录入", self.face_enrollment),
            ("人脸识别", self.face_recognition),
            ("数据管理", self.data_management),
            ("识别记录", self.recognition_records),
            ("关于", self.about)
        ]

        for text, command in functions:
            btn = tk.Button(
                nav_frame,
                text=text,
                command=command,
                bg="#34495e",
                fg="white",
                font=("Arial", 12),
                anchor="w",
                relief=tk.FLAT,
                padx=20,
                pady=15,
                width=15
            )
            btn.pack(fill=tk.X, pady=2)
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg="#2c3e50"))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(bg="#34495e"))

        # 右侧内容区域
        self.content_frame = tk.Frame(main_frame, bg="white")
        self.content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # 显示默认内容
        self.show_default_content()

    def show_default_content(self):
        """显示默认欢迎内容"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        welcome_text = tk.Label(
            self.content_frame,
            text="人脸识别管理系统\n\n请从左侧选择功能",
            font=("Arial", 16),
            bg="white",
            fg="#7f8c8d",
            justify=tk.CENTER
        )
        welcome_text.pack(expand=True, pady=100)

    def clear_content_frame(self):
        """清除内容区域"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def face_enrollment(self):
        """人脸录入功能"""
        self.clear_content_frame()

        title = tk.Label(
            self.content_frame,
            text="人脸录入",
            font=("Arial", 16, "bold"),
            bg="white"
        )
        title.pack(pady=20)

        # 录入界面内容
        tk.Label(self.content_frame, text="姓名:", bg="white").pack(pady=5)
        name_entry = tk.Entry(self.content_frame, width=30)
        name_entry.pack(pady=5)

        tk.Label(self.content_frame, text="学号:", bg="white").pack(pady=5)
        id_entry = tk.Entry(self.content_frame, width=30)
        id_entry.pack(pady=5)

        # 功能按钮框架
        btn_frame = tk.Frame(self.content_frame, bg="white")
        btn_frame.pack(pady=20)

        tk.Button(
            btn_frame,
            text="打开摄像头",
            command=self.open_camera_for_enrollment,
            bg="#3498db",
            fg="white",
            padx=15,
            pady=5
        ).pack(side=tk.LEFT, padx=10)

        tk.Button(
            btn_frame,
            text="从文件导入",
            command=self.import_face_from_file,
            bg="#3498db",
            fg="white",
            padx=15,
            pady=5
        ).pack(side=tk.LEFT, padx=10)

        tk.Button(
            btn_frame,
            text="开始录入",
            command=lambda: self.start_enrollment(name_entry.get(), id_entry.get()),
            bg="#2ecc71",
            fg="white",
            padx=15,
            pady=5
        ).pack(side=tk.LEFT, padx=10)

    def open_camera_for_enrollment(self):
        """打开摄像头进行人脸录入"""

        def take_photo(save_folder="photos"):
            """
            打开摄像头拍照并保存到指定文件夹

            参数:
                save_folder: 保存照片的文件夹路径
            """
            # 创建保存文件夹（如果不存在）
            if not os.path.exists(save_folder):
                os.makedirs(save_folder)

            # 打开默认摄像头
            cap = cv2.VideoCapture(0)

            if not cap.isOpened():
                print("无法打开摄像头")
                return

            print("摄像头已打开，按空格键拍照，按ESC键退出")

            # 在循环外加载字体（只加载一次）
            try:
                # 尝试多种可能的字体路径
                font_paths = [
                    "simhei.ttf",  # 当前目录
                    "C:/Windows/Fonts/simhei.ttf",  # Windows
                    "C:/Windows/Fonts/msyh.ttc",  # 微软雅黑
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"  # Linux
                ]

                font = None
                for font_path in font_paths:
                    try:
                        font = ImageFont.truetype(font_path, 30)
                        print(f"使用字体: {font_path}")
                        break
                    except:
                        continue

                if font is None:
                    font = ImageFont.load_default()
                    print("使用默认字体，中文可能显示异常")

            except Exception as e:
                print(f"字体加载错误: {e}")
                font = ImageFont.load_default()

            while True:
                # 读取一帧图像
                ret, frame = cap.read()

                if not ret:
                    print("无法获取图像帧")
                    break

                # 显示图像（添加中文文字）
                pil_img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                draw = ImageDraw.Draw(pil_img)

                # 添加中文提示文字（使用font参数）
                draw.text((50, 50), "按空格键拍照", font=font, fill=(0, 255, 0))  # 绿色
                draw.text((50, 100), "按ESC键退出", font=font, fill=(255, 0, 0))  # 红色

                # 转换回OpenCV格式
                frame_with_text = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

                cv2.imshow('Camera', frame_with_text)

                # 等待键盘输入
                key = cv2.waitKey(1) & 0xFF

                # 按空格键拍照
                if key == ord(' '):
                    # 生成文件名（使用当前时间）
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = os.path.join(save_folder, f"photo_{timestamp}.jpg")


                    # 保存照片（保存原始帧，不包含文字）
                    cv2.imwrite(filename, frame)
                    print(f"照片已保存: {filename}")
                    self.selected_files = [f'{filename}']
                    # 拍照后显示成功提示
                    print("拍照成功！")
                    break

                # 按ESC键退出
                elif key == 27:
                    print("程序已退出")
                    break

            # 释放摄像头资源
            cap.release()
            # 关闭所有OpenCV窗口
            cv2.destroyAllWindows()

        take_photo("D:\\pylearn\\learnProject1\\users\\face\\input")
        # 这里可以添加打开摄像头的代码

    def import_face_from_file(self):
        """从文件导入人脸图像"""
        file_paths = filedialog.askopenfilenames(
            parent=self.window,
            title="选择文件",
            filetypes=[
                ("支持的图片格式", "*.png *.jpg *.jpeg *.bmp *.gif"),
                ("PNG 图像", "*.png"),
                ("JPEG 图像", "*.jpg *.jpeg"),
                ("BMP 图像", "*.bmp"),
                ("GIF 图像", "*.gif")
            ]
        )



        if file_paths:
            self.selected_files = list(file_paths)
            added_count = self.file_op.add_files(self.selected_files)


            # 复制文件到目标文件夹
            destination_folder = 'D:\\pylearn\\learnProject1\\users\\face\\input'
            copied_count = 0

            for file_path in self.selected_files:
                if self.copy_single_file(file_path, destination_folder):
                    copied_count += 1

            print(f"成功复制了 {copied_count} 个文件")
            return added_count

        return 0

    def start_enrollment(self, name, user_id):
        """开始录入人脸数据"""
        if not name or not user_id:
            messagebox.showerror("错误", "请输入姓名和学号")
            return
        if self.selected_files == []:
            messagebox.showerror("错误", "请选择要导入的文件")
            return
        path =self.register_folder+ "/"+f"{user_id}"
        os.mkdir(path)
        copied_count = 0
        for file_path in self.selected_files:
            if self.copy_single_file(file_path, path):
                copied_count += 1

        print(f"成功复制了 {copied_count} 个文件")
        self.copy_single_file(self.input_folder,path)
        print("正在注册已知人脸...")
        self.Model.register_faces_from_folder(self.register_folder)
        print("\n正在识别图片中的人脸...")
        self.Model.process_folder(self.input_folder,self.output_folder)
        encoded_str_list=[]
        def encode_base64(file_path):
            with open(file_path, 'rb') as image_file:
                image_data = image_file.read()
                base64_encoded_data = base64.b64encode(image_data)
                base64_encoded_str = base64_encoded_data.decode('utf-8')
                return base64_encoded_str
        supported_formats = ('.jpg', '.jpeg', '.png', '.bmp')
        image_files = [f for f in os.listdir(self.output_folder)
                       if f.lower().endswith(supported_formats)]
        for i, image_file in enumerate(image_files):
            output_path = os.path.join(self.output_folder, image_file)
            encoded_str_list.append(encode_base64(output_path))
            print(f"处理 {i + 1}/{len(image_files)}: {image_file}")

        self.load_users_message()  #
        village = False
        for i in range (len(encoded_str_list)):
            for data in self.users_message:
                if data[0] == user_id and data[1]==name:
                    village = True
                    data[6]=encoded_str_list[i]

        self.save_users_message()

        self.file_op.clear_folder(self.input_folder)
        self.file_op.clear_folder(self.output_folder)
        self.file_op.clear_folder(self.register_folder)
        # 这里添加实际的人脸录入逻辑
        if village:
            messagebox.showinfo("成功", f"成功录入 {name} 的人脸数据")
        else:
            messagebox.showinfo("失败", "请输入正确的的学号与姓名")
        #print(f"开始录入 - 姓名: {name}, ID: {user_id}")

    def face_recognition(self):
        """人脸识别功能"""
        self.clear_content_frame()

        title = tk.Label(
            self.content_frame,
            text="人脸识别",
            font=("Arial", 16, "bold"),
            bg="white"
        )
        title.pack(pady=20)

        # 识别界面内容
        btn_frame = tk.Frame(self.content_frame, bg="white")
        btn_frame.pack(pady=50)

        tk.Button(
            btn_frame,
            text="实时识别",
            command=self.realtime_recognition,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 12),
            padx=20,
            pady=10
        ).pack(pady=10)

        tk.Button(
            btn_frame,
            text="图片识别",
            command=self.image_recognition,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 12),
            padx=20,
            pady=10
        ).pack(pady=10)

        # 结果显示区域
        result_frame = tk.Frame(self.content_frame, bg="white")
        result_frame.pack(pady=20, fill=tk.X, padx=50)

        tk.Label(result_frame, text="识别结果:", bg="white", font=("Arial", 12)).pack(anchor="w")
        self.recognition_result = tk.Label(
            result_frame,
            text="等待识别...",
            bg="white",
            fg="#7f8c8d",
            font=("Arial", 14),
            height=5
        )
        self.recognition_result.pack(pady=10)

    def realtime_recognition(self):
        """实时人脸识别"""
        self.Model.realtime_recognition(tolerance=0.5)  # 可以调整容忍度

        # 这里添加实时识别逻辑

    def image_recognition(self):
        """图片人脸识别"""

        file_paths = filedialog.askopenfilenames(
            parent=self.window,
            title="选择文件",
            filetypes=[
                ("支持的图片格式", "*.png *.jpg *.jpeg *.bmp *.gif"),
                ("PNG 图像", "*.png"),
                ("JPEG 图像", "*.jpg *.jpeg"),
                ("BMP 图像", "*.bmp"),
                ("GIF 图像", "*.gif")
            ]
        )

        if file_paths:
            self.selected_files = list(file_paths)

            # 复制文件到目标文件夹
            destination_folder = 'D:\\pylearn\\learnProject1\\users\\face\\input'
            copied_count = 0

            for file_path in self.selected_files:
                if self.copy_single_file(file_path, destination_folder):
                    copied_count += 1

            print(f"成功复制了 {copied_count} 个文件")


        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        parsed_data=self.Model.process_accuracy(self.input_folder)
        self.load_users_search()
        self.load_users_message()
        Pass_permit=False
        for name, percentage in parsed_data:
            if name == "未知人脸":
                self.users_search.append(
                    (f"{current_time}", f"{name}", f"{name}", f"{percentage}%")
                )
                continue
            for data in self.users_message:
                if data[0]==name:
                    self.users_search.append(
                        (f"{current_time}",f"{name}",f"{data[1]}",f"{percentage}%")
                    )
                    if data[2]==self.building_num:
                        Pass_permit=True
                    break


        self.save_users_search()
        self.file_op.clear_folder(self.input_folder)
        self.file_op.clear_folder(self.output_folder)
        text_list=[]
        for name, percentage in parsed_data:
            if name == "未知人脸":
                text_list.append((
                                    "  姓名 : "f"{name}"  "  学号 : "f"{name}""  楼号 : "   "未录入楼号""  通行权限 : "f"{Pass_permit}"))
            #messagebox.showinfo("信息", "图片识别功能待实现")
            else:
                text_list.append((
                                    "  姓名 : "f"{data[1]}"  "  学号 : "f"{data[0]}""  楼号 : "   f"{data[2]}""  通行权限 : "f"{Pass_permit}")
                    )
        multiline_text = "\n".join(text_list)
        self.recognition_result.config(text=f"{multiline_text}")
        self.file_op.clear_folder(self.input_folder)
        self.file_op.clear_folder(self.output_folder)

    #完成
    def data_management(self):
        """数据管理功能"""
        self.clear_content_frame()
        self.users_file_mess="users/users_message.json"
        def load_users_message():
            """加载用户消息数据并返回"""
            if os.path.exists(self.users_file_mess):
                with open(self.users_file_mess, 'r', encoding='utf-8') as f:
                    return json.load(f)  # 直接返回数据
            else:
                return []  # 如果文件不存在，返回空列表
        sample_data = load_users_message()  #
        village=True
        for data in sample_data:
            if data[0]==self.username:
                if data[5]=="用户":
                    village=False

        if village:

            title = tk.Label(
                self.content_frame,
                text="数据管理",
                font=("Arial", 16, "bold"),
                bg="white"
            )
            title.pack(pady=20)

            # 创建表格框架
            tree_frame = tk.Frame(self.content_frame, bg="white")
            tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

            # 创建滚动条
            scrollbar = ttk.Scrollbar(tree_frame)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

            # 创建表格
            columns = ("id", "name","building","room", "enroll_date", "status","face")
            self.data_tree = ttk.Treeview(
                tree_frame,
                columns=columns,
                show="headings",
                yscrollcommand=scrollbar.set
            )

            # 定义列
            self.data_tree.heading("id", text="用户ID")
            self.data_tree.heading("name", text="姓名")
            self.data_tree.heading("building", text="楼号")
            self.data_tree.heading("room", text="宿舍")
            self.data_tree.heading("enroll_date", text="录入日期")
            self.data_tree.heading("status", text="状态")
            self.data_tree.heading("face", text="面容")

            # 设置列宽
            self.data_tree.column("id", width=50)
            self.data_tree.column("name", width=100)
            self.data_tree.column("building", width=20)
            self.data_tree.column("room", width=20)
            self.data_tree.column("enroll_date", width=150)
            self.data_tree.column("status", width=100)
            self.data_tree.column("face", width=200)

            self.data_tree.pack(fill=tk.BOTH, expand=True)
            scrollbar.config(command=self.data_tree.yview)
            # 然后可以这样使用
            for data in sample_data:
                self.data_tree.insert("", tk.END, values=data)

            # 操作按钮框架
            btn_frame = tk.Frame(self.content_frame, bg="white")
            btn_frame.pack(pady=10)

            tk.Button(
                btn_frame,
                text="添加用户",
                command=self.add_user,
                bg="#3498db",
                fg="white"
            ).pack(side=tk.LEFT, padx=5)

            tk.Button(
                btn_frame,
                text="编辑用户",
                command=self.edit_user,
                bg="#2ecc71",
                fg="white"
            ).pack(side=tk.LEFT, padx=5)

            tk.Button(
                btn_frame,
                text="删除用户",
                command=self.delete_user,
                bg="#e74c3c",
                fg="white"
            ).pack(side=tk.LEFT, padx=5)

            tk.Button(
                btn_frame,
                text="导出数据",
                command=self.export_data,
                bg="#f39c12",
                fg="white"
            ).pack(side=tk.LEFT, padx=5)
        else:
            title = tk.Label(
                self.content_frame,
                text="数据管理",
                font=("Arial", 16, "bold"),
                bg="white"
            )
            title.pack(pady=20)
            data_label = tk.Label(
                self.content_frame,
                text="您无权查看该消息",
                font=("Arial", 12),  # 比标题小4号
                bg="white",
                fg="#666666"  # 灰色更柔和
            )
            data_label.pack(pady=5)

    # 完成
    def add_user(self):
        """添加用户"""
        self.load_users_message()
        self.load_users()

        independent_window = tk.Toplevel()  # 使用Toplevel而不是Tk创建子窗口
        independent_window.title("新建用户")
        independent_window.geometry("400x450")

        # 创建输入框
        tk.Label(independent_window, text="姓名:").pack()
        reg_name_entry = tk.Entry(independent_window)  # 去掉self.前缀，使用局部变量
        reg_name_entry.pack(pady=5)

        tk.Label(independent_window, text="学号:").pack()
        reg_username_entry = tk.Entry(independent_window)
        reg_username_entry.pack(pady=5)

        tk.Label(independent_window, text="密码:").pack()
        reg_password_entry = tk.Entry(independent_window, show="*")
        reg_password_entry.pack(pady=5)

        tk.Label(independent_window, text="楼号:").pack()
        reg_building_entry = tk.Entry(independent_window)
        reg_building_entry.pack(pady=5)

        tk.Label(independent_window, text="宿舍:").pack()
        reg_room_entry = tk.Entry(independent_window)
        reg_room_entry.pack(pady=5)

        tk.Label(independent_window, text="状态:").pack()
        reg_status_entry = tk.Entry(independent_window)  # 修正变量名拼写错误
        reg_status_entry.pack(pady=5)  # 修正为正确的变量名

        def confirm_add():
            # 在确认按钮的回调函数中获取值
            username = reg_username_entry.get()
            password = reg_password_entry.get()
            name = reg_name_entry.get()
            building = reg_building_entry.get()
            room = reg_room_entry.get()
            status = reg_status_entry.get()  # 修正变量名拼写错误

            # 验证输入是否为空
            if not all([username, password, name, building, room, status]):
                messagebox.showerror("错误", "所有字段都必须填写")
                return

            # 保存用户信息
            self.users[username] = password
            self.save_users()
            self.users_message.append(
                (f"{username}", f"{name}", f"{building}", f"{room}", f"{date.today()}", f"{status}", "无"))
            self.save_users_message()

            messagebox.showinfo("成功", f"用户 {name} 已成功添加")
            independent_window.destroy()

        tk.Button(independent_window, text="确认", command=confirm_add).pack(pady=10)

    # 完成
    def edit_user(self):
        """编辑用户"""
        selected = self.data_tree.selection()
        if not selected:

            messagebox.showwarning("警告", "请先选择一个用户")
            return
        else:

            self.load_users_message()

            independent_window = tk.Toplevel()  # 使用Toplevel而不是Tk创建子窗口
            independent_window.title("新建用户")
            independent_window.geometry("400x300")

            # 创建输入框
            tk.Label(independent_window, text="姓名:").pack()
            reg_name_entry = tk.Entry(independent_window)  # 去掉self.前缀，使用局部变量
            reg_name_entry.pack(pady=5)

            # tk.Label(independent_window, text="学号:").pack()
            # reg_username_entry = tk.Entry(independent_window)
            # reg_username_entry.pack(pady=5)

            # tk.Label(independent_window, text="密码:").pack()
            # reg_password_entry = tk.Entry(independent_window, show="*")
            # reg_password_entry.pack(pady=5)

            tk.Label(independent_window, text="楼号:").pack()
            reg_building_entry = tk.Entry(independent_window)
            reg_building_entry.pack(pady=5)

            tk.Label(independent_window, text="宿舍:").pack()
            reg_room_entry = tk.Entry(independent_window)
            reg_room_entry.pack(pady=5)

            tk.Label(independent_window, text="状态:").pack()
            reg_status_entry = tk.Entry(independent_window)  # 修正变量名拼写错误
            reg_status_entry.pack(pady=5)  # 修正为正确的变量名


            selected_str=selected[0]
            selected_num=int(selected_str[1:],16)-1

            def confirm_edit():
                # 在确认按钮的回调函数中获取值
                #username = reg_username_entry.get()
                #password = reg_password_entry.get()
                name = reg_name_entry.get()
                building = reg_building_entry.get()
                room = reg_room_entry.get()
                status = reg_status_entry.get()  # 修正变量名拼写错误

                # 验证输入是否为空
                if not all([name, building, room, status]):
                    messagebox.showerror("错误", "所有字段都必须填写")
                    return

                # 保存用户信息
                username=self.users_message[selected_num][0]
                self.users_message[selected_num]=(f"{username}", f"{name}", f"{building}", f"{room}", f"{date.today()}", f"{status}", "无")

                self.save_users_message()

                messagebox.showinfo("成功", f"用户 {name} 已成功修改")
                independent_window.destroy()

            tk.Button(independent_window, text="确认", command=confirm_edit).pack(pady=10)

    # 完成
    def delete_user(self):
        """删除用户"""
        self.load_users_message()
        self.load_users()
        selected = self.data_tree.selection()

        if not selected:

            messagebox.showwarning("警告", "请先选择一个用户")
            return
        else:

            selected_str = selected[0]
            selected_num = int(selected_str[1:], 16)-1
            key=self.users_message[selected_num][0]

            self.users_message.pop(selected_num)

            self.users.pop(f'{key}')


            self.save_users_message()
            self.save_users()
            flag=True

            messagebox.showinfo("成功", "已成功删除")

    # 完成

    def export_data(self):
        """导出数据"""
        self.load_users_message()
        filename ="宿舍人员信息表.xlsx"
        workbook = xw.Workbook(filename)  # 创建工作簿
        worksheet1 = workbook.add_worksheet("sheet1")  # 创建子表
        worksheet1.activate()  # 激活表
        title = ['序号', '学号', '姓名', '楼号', '宿舍', '入住时间', '身份', '头像']  # 设置表头
        worksheet1.write_row('A1', title)  # 从A1单元格开始写入表头
        i = 2  # 从第二行开始写入数据
        for j in range(len(self.users_message)):
            insertData = [ f"{j+1}",self.users_message[j][0], self.users_message[j][1], self.users_message[j][2],
                                     self.users_message[j][3], self.users_message[j][4], self.users_message[j][5],
                           self.users_message[j][6]]
            row = 'A' + str(i)
            worksheet1.write_row(row, insertData)
            i += 1
        workbook.close()  # 关闭表


        messagebox.showinfo("信息", "导出成功")

    # 完成

    def recognition_records(self):
        """识别记录功能"""
        self.clear_content_frame()
        self.load_users_search()

        title = tk.Label(
            self.content_frame,
            text="识别记录",
            font=("Arial", 16, "bold"),
            bg="white"
        )
        title.pack(pady=20)

        # 筛选框架
        filter_frame = tk.Frame(self.content_frame, bg="white")
        filter_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(filter_frame, text="日期筛选:", bg="white").pack(side=tk.LEFT)

        # 日期选择
        start_date = tk.Entry(filter_frame, width=12)
        start_date.insert(0, "2023-01-01")
        start_date.pack(side=tk.LEFT, padx=5)

        tk.Label(filter_frame, text="至", bg="white").pack(side=tk.LEFT, padx=5)

        end_date = tk.Entry(filter_frame, width=12)
        end_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        end_date.pack(side=tk.LEFT, padx=5)

        tk.Button(
            filter_frame,
            text="查询",
            command=lambda: self.filter_records(start_date.get(), end_date.get()),
            bg="#3498db",
            fg="white"
        ).pack(side=tk.LEFT, padx=10)

        # 记录表格
        record_frame = tk.Frame(self.content_frame, bg="white")
        record_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 创建滚动条
        scrollbar = ttk.Scrollbar(record_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 创建表格
        columns = ("time", "user_id", "name", "confidence")
        self.record_tree = ttk.Treeview(
            record_frame,
            columns=columns,
            show="headings",
            yscrollcommand=scrollbar.set
        )

        # 定义列
        self.record_tree.heading("time", text="识别时间")
        self.record_tree.heading("user_id", text="用户ID")
        self.record_tree.heading("name", text="姓名")
        self.record_tree.heading("confidence", text="置信度")

        self.record_tree.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.record_tree.yview)
        # tk.Button(
        #     filter_frame,
        #     text="查询",
        #     command=lambda: self.filter_records(start_date.get(), end_date.get(),self.record_tree),
        #     bg="#3498db",
        #     fg="white"
        # ).pack(side=tk.LEFT, padx=10)
        # 添加示例记录
        sample_records = self.users_search

        for record in sample_records:
            self.record_tree.insert("", tk.END, values=record)

    def filter_records(self, start_date, end_date):
        """筛选识别记录"""
        show_list=[]
        self.load_users_search()
        for i in range (len(self.users_search)):
            data=self.users_search[i]
            if data[0]>start_date:
                break
        for j in range(len(self.users_search) - 1, -1, -1):
            data = self.users_search[j]
            if data[0]<end_date:
                break

                # 记录表格
        record_frame = tk.Frame(self.content_frame, bg="white")
        record_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 创建滚动条
        scrollbar = ttk.Scrollbar(record_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

                    # 创建表格
        columns = ("time", "user_id", "name", "confidence")
        self.record_tree = ttk.Treeview(
                    record_frame,
                    columns=columns,
                    show="headings",
                    yscrollcommand=scrollbar.set
                )

                # 定义列
        self.record_tree.heading("time", text="识别时间")
        self.record_tree.heading("user_id", text="用户ID")
        self.record_tree.heading("name", text="姓名")
        self.record_tree.heading("confidence", text="置信度")

        self.record_tree.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.record_tree.yview)

                # 添加示例记录
        sample_records = self.users_search[i:j]

        for record in sample_records:
            self.record_tree.insert("", tk.END, values=record)

        messagebox.showinfo("信息", f"筛选记录从 {start_date} 到 {end_date}")
        # 这里添加筛选逻辑

    def about(self):
        """关于页面"""
        self.clear_content_frame()

        title = tk.Label(
            self.content_frame,
            text="关于系统",
            font=("Arial", 16, "bold"),
            bg="white"
        )
        title.pack(pady=20)

        # 关于信息
        about_text = """
        人脸识别管理系统 v1.0

        功能简介：
        - 人脸录入：采集和录入人脸数据
        - 人脸识别：实时或图片方式识别人脸
        - 数据管理：管理用户数据和系统设置
        - 识别记录：查看历史识别记录和统计

        开发团队：李博
        联系电话：###########
        邮箱：3449157740@qq.com
        """

        about_label = tk.Label(
            self.content_frame,
            text=about_text,
            bg="white",
            justify=tk.LEFT,
            font=("Arial", 11)
        )
        about_label.pack(pady=20)

        # 版权信息
        copyright_label = tk.Label(
            self.content_frame,
            text="© 2025 版权所有",
            bg="white",
            fg="#7f8c8d",
            font=("Arial", 10)
        )
        copyright_label.pack(side=tk.BOTTOM, pady=10)

    def logout(self):
        """退出系统"""
        if messagebox.askyesno("确认", "确定要退出系统吗？"):
            self.window.destroy()


# 修改之前的登录系统，使其在登录成功后打开主系统界面
class LoginSystem:
    # ... (之前的登录系统代码保持不变)

    def login(self):
        """处理登录"""
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showerror("错误", "请输入用户名和密码")
            return

        if username in self.users and self.users[username] == password:
            messagebox.showinfo("成功", f"欢迎回来，{username}！")
            # 登录成功后打开主系统界面
            self.window.destroy()  # 关闭登录窗口
            MainSystem(username)  # 打开主系统
        else:
            messagebox.showerror("错误", "用户名或密码不正确")


class FileDialogWrapper:
    @staticmethod
    def get_open_file_names(parent=None):
        """创建临时的 QApplication 来显示文件对话框"""
        app = QApplication.instance()
        if not app:
            app = QApplication(sys.argv)

        files, _ = QFileDialog.getOpenFileNames(
            parent,  # 可以是 None
            '选择文件',
            '',
            '所有文件 (*.*)'
        )
        return files
# 测试代码
if __name__ == "__main__":
    # 直接测试主系统界面
    test_window = tk.Tk()
    test_window.withdraw()  # 隐藏主窗口
    MainSystem("测试用户")
    test_window.mainloop()