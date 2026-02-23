import json
import os
import pickle
from datetime import datetime
import cv2
import face_recognition
import numpy as np
from PIL import Image, ImageDraw
from pathlib import Path
import warnings

warnings.filterwarnings("ignore")


class FaceRecognitionSystem:
    def __init__(self):
        self.known_face_encodings = []
        self.known_face_names = []
        self.encoding_file = "known_faces.dat"

        self.capture_save_path = "users/face/shot"  # 新增保存路径属性
        self.users_file_search = "users/users_search.json"
        self.users_file_mess = "users/users_message.json"

        # 创建保存目录
        os.makedirs(self.capture_save_path, exist_ok=True)

        # 加载已知的人脸编码
        self.load_known_faces()

        self.load_users_message()



    def load_known_faces(self):
        """加载已知的人脸编码"""
        if os.path.exists(self.encoding_file):
            try:
                with open(self.encoding_file, 'rb') as f:
                    data = pickle.load(f)
                    self.known_face_encodings = data['encodings']
                    self.known_face_names = data['names']
                print(f"已加载 {len(self.known_face_names)} 个已知人脸")
            except:
                print("无法加载已知人脸数据，将重新创建")


    def load_users_search(self):
        """加载用户数据"""
        if os.path.exists(self.users_file_search):
            with open(self.users_file_search, 'r') as f:

                self.users_search = json.load(f)
        else:
            self.users_search = []

    def load_users_message(self):
        """加载用户数据"""
        if os.path.exists(self.users_file_mess):
            with open(self.users_file_mess, 'r') as f:

                self.users_message = json.load(f)
        else:
            self.users_message = []

    def save_users_search(self):
        """以元组列表形式保存用户数据"""

        with open(self.users_file_search, 'w') as f:

            json.dump(self.users_search,f,indent=2)

    def save_known_faces(self):
        """保存已知的人脸编码"""
        data = {
            'encodings': self.known_face_encodings,
            'names': self.known_face_names
        }
        with open(self.encoding_file, 'wb') as f:
            pickle.dump(data, f)
        print(f"已保存 {len(self.known_face_names)} 个人脸数据")

    def register_face(self, image_path, person_name):
        """
        注册新的人脸

        Args:
            image_path: 包含人脸的图片路径
            person_name: 人名标识
        """
        # 加载图片
        image = face_recognition.load_image_file(image_path)

        # 检测人脸
        face_locations = face_recognition.face_locations(image)

        if len(face_locations) == 0:
            print(f"在 {image_path} 中未检测到人脸")
            return False

        # 获取人脸编码
        face_encodings = face_recognition.face_encodings(image, face_locations)

        # 保存第一个人脸的编码（假设图片中只有一个人）
        self.known_face_encodings.append(face_encodings[0])
        self.known_face_names.append(person_name)

        print(f"已注册: {person_name}")
        self.save_known_faces()
        return True

    def register_faces_from_folder(self, folder_path):
        """
        从文件夹批量注册人脸
        文件夹结构：person_name/image.jpg
        """

        folder_path = Path(folder_path)
        if not folder_path.exists():
            print(f"文件夹 {folder_path} 不存在")
            return

        registered_count = 0
        for person_dir in folder_path.iterdir():
            if person_dir.is_dir():
                person_name = person_dir.name
                for image_file in person_dir.glob('*.*'):
                    if image_file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp']:
                        if self.register_face(str(image_file), person_name):
                            registered_count += 1
                            break  # 每个人只注册一张图片

        print(f"总共注册了 {registered_count} 个人")

    def recognize_faces(self, image_path, tolerance=0.6):
        """
        识别图片中的人脸

        Args:
            image_path: 待识别的图片路径
            tolerance: 匹配容忍度，值越小越严格

        Returns:
            list: 识别结果列表，每个元素为 (name, location)
        """
        # 加载图片
        image = face_recognition.load_image_file(image_path)

        # 检测人脸位置
        face_locations = face_recognition.face_locations(image)

        if not face_locations:
            return []

        # 获取所有人脸的编码
        face_encodings = face_recognition.face_encodings(image, face_locations)

        recognition_results = []

        for face_encoding, face_location in zip(face_encodings, face_locations):
            # 与已知人脸进行比较
            matches = face_recognition.compare_faces(
                self.known_face_encodings, face_encoding, tolerance=tolerance
            )

            name = "Unknown"

            # 如果找到匹配
            if True in matches:
                # 找到最佳匹配
                face_distances = face_recognition.face_distance(
                    self.known_face_encodings, face_encoding
                )
                best_match_index = np.argmin(face_distances)

                if matches[best_match_index]:
                    name = self.known_face_names[best_match_index]
                    confidence = 1 - face_distances[best_match_index]
                    name = f"{name} ({confidence:.2%})"

            recognition_results.append((name, face_location))

        return recognition_results

    def process_folder(self, input_folder, output_folder):
        """
        处理文件夹中的所有图片

        Args:
            input_folder: 输入文件夹路径
            output_folder: 输出文件夹路径
        """
        os.makedirs(output_folder, exist_ok=True)

        supported_formats = ('.jpg', '.jpeg', '.png', '.bmp')
        image_files = [f for f in os.listdir(input_folder)
                       if f.lower().endswith(supported_formats)]

        print(f"找到 {len(image_files)} 张图片需要处理")

        for i, image_file in enumerate(image_files):
            input_path = os.path.join(input_folder, image_file)
            output_path = os.path.join(output_folder, f"recognized_{image_file}")

            print(f"处理 {i + 1}/{len(image_files)}: {image_file}")

            try:
                # 识别图片中的人脸
                results = self.recognize_faces(input_path)

                # 加载图片并绘制结果
                image = Image.open(input_path)
                draw = ImageDraw.Draw(image)


                for name, (top, right, bottom, left) in results:
                    # 绘制人脸框
                    draw.rectangle([left, top, right, bottom], outline="red", width=3)
                    print((top, right, bottom, left))
                    # 绘制姓名标签
                    label = name
                    draw.rectangle([left, bottom, right, bottom + 20], fill="red")
                    draw.text((left + 5, bottom + 5), label, fill="white")
                    image=image.crop((left, top, right, bottom+20))

                # 保存结果
                image.save(output_path)
                print(f"识别完成: {len(results)} 张人脸，保存至 {output_path}")

            except Exception as e:
                print(f"处理 {image_file} 时出错: {e}")

    # 可以添加以下功能：

    # 1. 实时摄像头识别
    def realtime_recognition(self, tolerance=0.6):
        self.load_users_search()
        self.load_users_message()


        try:
            video_capture = cv2.VideoCapture(0)

            if not video_capture.isOpened():
                print("错误：无法访问摄像头")
                return False

            print("实时人脸识别已启动")
            print("按 'esc' 键退出")
            print("按 '空格' 键捕获当前帧并保存")

            frame_count = 0

            while True:
                ret, frame = video_capture.read()
                if not ret:
                    print("错误：无法读取摄像头画面")
                    break

                frame_count += 1

                # 每2帧处理一次以提高性能
                if frame_count % 2 == 0:
                    continue

                # 调整尺寸以提高处理速度
                small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)

                # 确保数据类型正确
                rgb_small_frame = np.ascontiguousarray(small_frame[:, :, ::-1], dtype=np.uint8)

                try:
                    # 人脸检测
                    face_locations = face_recognition.face_locations(rgb_small_frame)
                    face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

                    for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                        # 缩放坐标回原始尺寸
                        top, right, bottom, left = top * 4, right * 4, bottom * 4, left * 4

                        # 人脸匹配
                        matches = face_recognition.compare_faces(
                            self.known_face_encodings, face_encoding, tolerance=tolerance
                        )

                        name = "Unknown"
                        confidence = 0

                        if True in matches:
                            face_distances = face_recognition.face_distance(
                                self.known_face_encodings, face_encoding
                            )
                            best_match_index = np.argmin(face_distances)

                            if matches[best_match_index]:
                                confidence = 1 - face_distances[best_match_index]
                                if confidence > 0.6:  # 置信度阈值
                                    name = self.known_face_names[best_match_index]
                                    display_text = f"{name} ({confidence:.1%})"
                                else:
                                    display_text = "Unknown"
                            else:
                                display_text = "Unknown"
                        else:
                            display_text = "Unknown"

                        # 绘制结果
                        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                        cv2.rectangle(frame, (left, bottom - 25), (right, bottom), (0, 255, 0), cv2.FILLED)
                        cv2.putText(frame, display_text, (left + 6, bottom - 6),
                                    cv2.FONT_HERSHEY_DUPLEX, 0.5, (255, 255, 255), 1)

                except Exception as e:
                    print(f"处理帧时出错: {e}")
                    continue


                if frame_count % 99 == 0:
                    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    for data in self.users_message:
                        if data[0]==name:
                            self.users_search.append((f"{current_time}", f"{data[0]}", f"{data[1]}", f"{confidence:.2%}"))
                            self.save_users_search()


                # 显示帧率信息
                cv2.putText(frame, "Press 'esc' to quit", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

                cv2.imshow('Real-time Face Recognition', frame)

                key = cv2.waitKey(1) & 0xFF
                if key == 27:
                    break
                elif key == ord(' '):
                    # 使用类属性中的保存路径
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                    filename = os.path.join(self.capture_save_path, f"captured_{timestamp}.jpg")
                    cv2.imwrite(filename, frame)
                    print(f"帧已保存为: {filename}")

            video_capture.release()
            cv2.destroyAllWindows()
            return True

        except Exception as e:
            print(f"实时识别过程中发生错误: {e}")
            return False

    # 2. 批量训练功能
    def batch_train(self, training_folder):
        """批量训练多张图片提高识别准确率"""
        pass
    def process_accuracy(self,input_folder):


        supported_formats = ('.jpg', '.jpeg', '.png', '.bmp')
        image_files = [f for f in os.listdir(input_folder)
                       if f.lower().endswith(supported_formats)]

        print(f"找到 {len(image_files)} 张图片需要处理")
        face_list=[]
        for i, image_file in enumerate(image_files):
            input_path = os.path.join(input_folder, image_file)


            print(f"处理 {i + 1}/{len(image_files)}: {image_file}")

            try:
                # 识别图片中的人脸
                results = self.recognize_faces(input_path)

                # 加载图片并绘制结果



                for name, (top, right, bottom, left) in results:
                    # 绘制人脸框
                    print((top, right, bottom, left))
                    # 绘制姓名标签
                    label = name
                    face_list.append(name)

            except Exception as e:
                print(f"处理 {image_file} 时出错: {e}")



        def parse_list(text_list):
            results = []
            for text in text_list:
                if text=='Unknown':
                    results.append(("未知人脸","0"))
                    continue
                name = text.split(' (')[0]
                percentage = text.split(' (')[1].replace('%)', '')
                results.append((name, percentage))
            return results

        parsed_data = parse_list(face_list)
        return parsed_data


    # 3. 人脸验证功能


if __name__ == "__main__":
    face_system = FaceRecognitionSystem()

    # 加载已知人脸数据
    face_system.load_known_faces()

    # 启动实时识别
    face_system.realtime_recognition(tolerance=0.5)  # 可以调整容忍度