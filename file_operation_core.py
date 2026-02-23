import os
import shutil
from typing import List, Dict


class FileOperationCore:
    """纯文件操作核心类，不包含任何UI代码"""

    def __init__(self):
        self.selected_files = []
        self.target_folder = None

    def add_files(self, file_paths: List[str]) -> int:
        """添加文件到列表"""
        added_count = 0
        for file_path in file_paths:
            if os.path.exists(file_path) and file_path not in self.selected_files:
                self.selected_files.append(file_path)
                added_count += 1
        return added_count

    def clear_folder(self,folder_path):
        try:
            for item in os.listdir(folder_path):
                item_path = os.path.join(folder_path, item)
                if os.path.isfile(item_path):
                    os.remove(item_path)
                elif os.path.isdir(item_path):
                    self.clear_folder(item_path)
                    os.rmdir(item_path)
        except PermissionError:
            print(f"权限不足: {item_path}")
        except Exception as e:
            print(f"错误: {e}")

    def move_files(self, overwrite_callback=None) -> Dict:
        """移动文件的核心方法"""
        # 实现文件移动逻辑...
        pass

