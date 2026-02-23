# import sys
# import os
# import shutil
# from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
#                              QHBoxLayout, QPushButton, QListWidget, QLabel,
#                              QFileDialog, QMessageBox, QListWidgetItem, QProgressBar)
# from PyQt5.QtCore import Qt
#
# import file_operation_core
#
#
# class FileMoverApp(QMainWindow):
#     """A
#     文件移动工具主窗口类
#     提供图形界面让用户选择文件并移动到指定文件夹
#     """
#
#     def __init__(self):
#         """
#         初始化文件移动工具窗口
#         """
#         super().__init__()  # 调用父类QMainWindow的构造函数
#         self.initUI()  # 初始化用户界面
#         self.selected_files = []  # 存储用户选择的文件路径列表
#
#     def initUI(self):
#         """
#         初始化用户界面组件和布局
#         """
#         # 设置窗口标题和初始大小位置
#         self.setWindowTitle('文件移动工具')
#         self.setGeometry(300, 300, 700, 500)  # (x, y, width, height)
#
#         # 创建中央部件和主布局
#         central_widget = QWidget()
#         self.setCentralWidget(central_widget)
#         layout = QVBoxLayout()
#         central_widget.setLayout(layout)
#
#         # 标题标签
#         title_label = QLabel('文件移动工具')
#         title_label.setAlignment(Qt.AlignCenter)  # 文本居中对齐
#         title_label.setStyleSheet('font-size: 18px; font-weight: bold; margin: 10px;')
#         layout.addWidget(title_label)
#
#         # 文件选择区域 - 使用水平布局分割左右面板
#         file_layout = QHBoxLayout()
#
#         # 左侧面板：文件列表和操作按钮
#         left_panel = QVBoxLayout()
#         self.file_list = QListWidget()  # 创建列表部件显示已选文件
#         left_panel.addWidget(QLabel('已选择的文件:'))
#         left_panel.addWidget(self.file_list)
#
#         # 文件操作按钮
#         btn_add = QPushButton('添加文件')
#         btn_add.clicked.connect(self.add_files)  # 连接按钮点击信号到槽函数
#
#         btn_remove = QPushButton('移除选中')
#         btn_remove.clicked.connect(self.remove_selected)
#
#         btn_clear = QPushButton('清空列表')
#         btn_clear.clicked.connect(self.clear_list)
#
#         # 将按钮添加到左侧面板
#         left_panel.addWidget(btn_add)
#         left_panel.addWidget(btn_remove)
#         left_panel.addWidget(btn_clear)
#
#         # 右侧面板：目标文件夹选择和文件移动操作
#         right_panel = QVBoxLayout()
#         self.target_label = QLabel('未选择目标文件夹')  # 显示目标文件夹路径
#         btn_target = QPushButton('选择目标文件夹')
#         btn_target.clicked.connect(self.select_target_folder)
#
#         self.progress_bar = QProgressBar()  # 进度条，显示文件移动进度
#         self.progress_bar.setVisible(False)  # 初始隐藏进度条
#
#         btn_move = QPushButton('移动文件')
#         btn_move.clicked.connect(self.move_files)
#
#         # 将部件添加到右侧面板
#         right_panel.addWidget(QLabel('目标文件夹:'))
#         right_panel.addWidget(self.target_label)
#         right_panel.addWidget(btn_target)
#         right_panel.addWidget(self.progress_bar)
#         right_panel.addWidget(btn_move)
#         right_panel.addStretch()  # 添加弹性空间，使部件靠上对齐
#
#         # 将左右面板添加到水平布局，左侧占2/3空间，右侧占1/3空间
#         file_layout.addLayout(left_panel, 2)
#         file_layout.addLayout(right_panel, 1)
#
#         # 将文件选择区域添加到主布局
#         layout.addLayout(file_layout)
#
#         # 状态栏 - 显示操作状态信息
#         self.statusBar().showMessage('准备就绪')
#
#     def add_files(self):
#         """
#         打开文件选择对话框，让用户选择一个或多个文件
#         将选择的文件添加到文件列表
#         """
#         # 弹出文件选择对话框，允许选择多个文件
#         files, _ = QFileDialog.getOpenFileNames(
#             self,  # 父窗口
#             '选择文件',  # 对话框标题
#             '',  # 初始目录（空字符串表示当前目录）
#             '所有文件 (*.*)'  # 文件过滤器
#         )
#
#         # 如果用户选择了文件（未点击取消）
#         if files:
#             for file in files:
#                 # 避免重复添加相同文件
#                 if file not in self.selected_files:
#                     self.selected_files.append(file)  # 添加到内部列表
#                     item = QListWidgetItem(file)  # 创建列表项
#                     self.file_list.addItem(item)  # 添加到列表部件
#
#             # 更新状态栏信息
#             self.statusBar().showMessage(f'已添加 {len(files)} 个文件')
#
#     def remove_selected(self):
#         """
#         从文件列表中移除用户选中的文件
#         """
#         # 获取列表部件中所有选中的项
#         selected_items = self.file_list.selectedItems()
#
#         # 如果没有选中任何项，显示警告
#         if not selected_items:
#             QMessageBox.warning(self, '警告', '请先选择要移除的文件')
#             return
#
#         # 遍历所有选中的项并移除
#         for item in selected_items:
#             self.selected_files.remove(item.text())  # 从内部列表移除
#             self.file_list.takeItem(self.file_list.row(item))  # 从列表部件移除
#
#     def clear_list(self):
#         """
#         清空文件列表中的所有文件
#         """
#         self.selected_files.clear()  # 清空内部列表
#         self.file_list.clear()  # 清空列表部件
#         self.statusBar().showMessage('已清空文件列表')  # 更新状态栏
#
#     def select_target_folder(self):
#         """
#         打开文件夹选择对话框，让用户选择目标文件夹
#         """
#         # 弹出文件夹选择对话框
#         folder = QFileDialog.getExistingDirectory(self, '选择目标文件夹')
#
#         # 如果用户选择了文件夹（未点击取消）
#         if folder:
#             self.target_folder = folder  # 存储目标文件夹路径
#             self.target_label.setText(folder)  # 更新标签显示
#             self.statusBar().showMessage(f'目标文件夹: {folder}')  # 更新状态栏
#
#     def move_files(self):
#         """
#         将选中的文件移动到目标文件夹
#         处理文件覆盖确认和移动过程中的错误
#         """
#         # 检查是否已选择目标文件夹
#         if not hasattr(self, 'target_folder'):
#             QMessageBox.warning(self, '警告', '请先选择目标文件夹')
#             return
#
#         # 检查是否已选择要移动的文件
#         if not self.selected_files:
#             QMessageBox.warning(self, '警告', '请先添加要移动的文件')
#             return
#
#         # 显示进度条并设置范围
#         self.progress_bar.setVisible(True)
#         self.progress_bar.setMaximum(len(self.selected_files))
#         self.progress_bar.setValue(0)  # 初始值为0
#
#         moved_count = 0  # 成功移动的文件计数
#         skipped_count = 0  # 跳过的文件计数（用户选择不覆盖）
#
#         # 遍历所有选中的文件
#         for i, file_path in enumerate(self.selected_files):
#             try:
#                 # 获取文件名（不含路径）
#                 file_name = os.path.basename(file_path)
#                 # 构建目标路径
#                 target_path = os.path.join(self.target_folder, file_name)
#
#                 # 检查目标位置是否已存在同名文件
#                 if os.path.exists(target_path):
#                     # 弹出对话框询问用户是否覆盖
#                     reply = QMessageBox.question(
#                         self,  # 父窗口
#                         '文件已存在',  # 标题
#                         f'文件 "{file_name}" 已存在于目标文件夹中。是否覆盖?',  # 消息
#                         QMessageBox.Yes | QMessageBox.No,  # 按钮
#                         QMessageBox.No  # 默认按钮
#                     )
#                     # 如果用户选择不覆盖，跳过此文件
#                     if reply == QMessageBox.No:
#                         skipped_count += 1
#                         continue
#
#                 # 移动文件到目标位置
#                 shutil.move(file_path, target_path)
#                 moved_count += 1  # 增加成功计数
#
#             except Exception as e:
#                 # 处理移动过程中可能出现的异常（如权限不足、文件被占用等）
#                 QMessageBox.critical(self, '错误', f'移动文件时出错: {str(e)}')
#
#             finally:
#                 # 无论成功失败，都更新进度条
#                 self.progress_bar.setValue(i + 1)
#
#         # 移动完成后重置界面
#         self.selected_files = []  # 清空文件列表
#         self.file_list.clear()  # 清空列表部件
#         self.progress_bar.setVisible(False)  # 隐藏进度条
#
#         # 显示操作结果
#         self.statusBar().showMessage(f'移动完成: {moved_count} 个文件已移动, {skipped_count} 个文件跳过')
#         QMessageBox.information(
#             self,
#             '完成',
#             f'文件移动完成!\n已移动: {moved_count} 个文件\n跳过: {skipped_count} 个文件'
#         )
#
#
# class YourOtherClass(QWidget):  # 假设这是一个QWidget子类
#     def __init__(self):
#         super().__init__()
#         self.file_op = file_operation_core.FileOperationCore()
#
#     def open_file_dialog(self):
#         # 正确传递self作为父窗口
#         added_count = self.file_op.add_files_via_dialog(parent=self)
#
# if __name__ == '__main__':
#     """
#     程序入口点
#     """
#     # 创建QApplication实例，管理GUI应用程序的控制流和主要设置
#     app = QApplication(sys.argv)
#
#     # 创建主窗口实例
#     window = FileMoverApp()
#
#     # 显示窗口
#     window.show()
#
#     # 进入应用程序的主事件循环，等待用户操作
#     # sys.exit()确保应用程序正常退出
#     sys.exit(app.exec_())