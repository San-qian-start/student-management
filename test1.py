import cv2
import os
from datetime import datetime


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

    while True:
        # 读取一帧图像
        ret, frame = cap.read()

        if not ret:
            print("无法获取图像帧")
            break

        # 显示图像
        cv2.imshow('Camera', frame)

        # 等待键盘输入
        key = cv2.waitKey(1) & 0xFF

        # 按空格键拍照
        if key == ord(' '):
            # 生成文件名（使用当前时间）
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(save_folder, f"photo_{timestamp}.jpg")

            # 保存照片
            cv2.imwrite(filename, frame)
            print(f"照片已保存: {filename}")

            # 拍照后关闭摄像头并退出
            break

        # 按ESC键退出
        elif key == 27:
            print("程序已退出")
            break

    # 释放摄像头资源
    cap.release()
    # 关闭所有OpenCV窗口
    cv2.destroyAllWindows()


if __name__ == "__main__":
    take_photo("photos")