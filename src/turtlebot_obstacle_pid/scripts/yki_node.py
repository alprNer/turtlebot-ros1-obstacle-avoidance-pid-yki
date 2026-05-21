#!/usr/bin/env python3

import os
import signal
import subprocess
import math

import rospy
import cv2
from cv_bridge import CvBridge

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QImage, QPixmap, QFont
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout,
    QHBoxLayout, QGridLayout, QFrame, QMessageBox
)

from sensor_msgs.msg import Image, LaserScan
from geometry_msgs.msg import Twist


class TurtleBotYKI(QWidget):
    def __init__(self):
        super().__init__()

        rospy.init_node("turtlebot_yki_node", anonymous=True)

        self.bridge = CvBridge()

        self.current_image = None
        self.front_distance = 0.0
        self.left_distance = 0.0
        self.right_distance = 0.0

        self.linear_velocity = 0.0
        self.angular_velocity = 0.0

        self.controller_process = None
        self.active_mode = "IDLE"

        
        self.wheel_radius = 0.033
        self.wheel_separation = 0.287

        self.cmd_pub = rospy.Publisher("/cmd_vel", Twist, queue_size=10)

        rospy.Subscriber("/camera/rgb/image_raw", Image, self.camera_callback)
        rospy.Subscriber("/scan", LaserScan, self.scan_callback)
        rospy.Subscriber("/cmd_vel", Twist, self.cmd_callback)

        self.init_ui()

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_ui)
        self.timer.start(100)

    def init_ui(self):
        self.setWindowTitle("TurtleBot ROS1 Yer Kontrol İstasyonu")
        self.setMinimumSize(1200, 720)

        self.setStyleSheet("""
            QWidget {
                background-color: #0f172a;
                color: #e5e7eb;
                font-family: Arial;
            }

            QLabel {
                color: #e5e7eb;
            }

            QFrame {
                background-color: #111827;
                border: 1px solid #1f2937;
                border-radius: 18px;
            }

            QPushButton {
                background-color: #2563eb;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 14px;
                font-size: 15px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #1d4ed8;
            }

            QPushButton#stopButton {
                background-color: #dc2626;
            }

            QPushButton#stopButton:hover {
                background-color: #b91c1c;
            }

            QPushButton#neutralButton {
                background-color: #374151;
            }

            QPushButton#neutralButton:hover {
                background-color: #4b5563;
            }
        """)

        main_layout = QHBoxLayout()
        main_layout.setSpacing(18)
        main_layout.setContentsMargins(18, 18, 18, 18)

        # Sol panel: kamera
        camera_panel = QFrame()
        camera_layout = QVBoxLayout()
        camera_layout.setContentsMargins(16, 16, 16, 16)

        title = QLabel("TurtleBot Kamera Görüntüsü")
        title.setFont(QFont("Arial", 20, QFont.Bold))

        self.camera_label = QLabel("Kamera bekleniyor...")
        self.camera_label.setAlignment(Qt.AlignCenter)
        self.camera_label.setMinimumSize(720, 520)
        self.camera_label.setStyleSheet("""
            QLabel {
                background-color: #020617;
                border-radius: 14px;
                color: #64748b;
                font-size: 18px;
            }
        """)

        camera_layout.addWidget(title)
        camera_layout.addWidget(self.camera_label)
        camera_panel.setLayout(camera_layout)

        # Sağ panel
        right_panel = QVBoxLayout()
        right_panel.setSpacing(14)

        header_card = QFrame()
        header_layout = QVBoxLayout()
        header_layout.setContentsMargins(16, 16, 16, 16)

        self.mode_label = QLabel("Aktif Mod: BOSTA")
        self.mode_label.setFont(QFont("Arial", 20, QFont.Bold))

        self.status_label = QLabel("Sistem hazır. Bir kontrol modu seç.")
        self.status_label.setStyleSheet("color: #94a3b8; font-size: 14px;")

        header_layout.addWidget(self.mode_label)
        header_layout.addWidget(self.status_label)
        header_card.setLayout(header_layout)

        sensor_card = QFrame()
        sensor_layout = QGridLayout()
        sensor_layout.setContentsMargins(16, 16, 16, 16)
        sensor_layout.setSpacing(12)

        self.front_label = self.create_metric("Front", "0.00 m")
        self.left_label = self.create_metric("Left", "0.00 m")
        self.right_label = self.create_metric("Right", "0.00 m")

        sensor_layout.addWidget(self.front_label, 0, 0)
        sensor_layout.addWidget(self.left_label, 0, 1)
        sensor_layout.addWidget(self.right_label, 1, 0)
        sensor_card.setLayout(sensor_layout)

        velocity_card = QFrame()
        velocity_layout = QGridLayout()
        velocity_layout.setContentsMargins(16, 16, 16, 16)
        velocity_layout.setSpacing(12)

        self.linear_label = self.create_metric("Linear Velocity", "0.000 m/s")
        self.angular_label = self.create_metric("Angular Velocity", "0.000 rad/s")
        self.left_motor_label = self.create_metric("Left Wheel", "0.000 rad/s")
        self.right_motor_label = self.create_metric("Right Wheel", "0.000 rad/s")

        velocity_layout.addWidget(self.linear_label, 0, 0)
        velocity_layout.addWidget(self.angular_label, 0, 1)
        velocity_layout.addWidget(self.left_motor_label, 1, 0)
        velocity_layout.addWidget(self.right_motor_label, 1, 1)
        velocity_card.setLayout(velocity_layout)

        control_card = QFrame()
        control_layout = QVBoxLayout()
        control_layout.setContentsMargins(16, 16, 16, 16)
        control_layout.setSpacing(12)

        control_title = QLabel("Kontrol Modları")
        control_title.setFont(QFont("Arial", 18, QFont.Bold))

        self.move_stop_button = QPushButton("Move - Stop - Rotate Başlat")
        self.pid_button = QPushButton("PID Controller Başlat")
        self.stop_button = QPushButton("Kontrolü Durdur")
        self.emergency_button = QPushButton("ACİL DURDUR")

        self.stop_button.setObjectName("neutralButton")
        self.emergency_button.setObjectName("stopButton")

        self.move_stop_button.clicked.connect(self.start_move_stop_rotate)
        self.pid_button.clicked.connect(self.start_pid_controller)
        self.stop_button.clicked.connect(self.stop_controller)
        self.emergency_button.clicked.connect(self.emergency_stop)

        control_layout.addWidget(control_title)
        control_layout.addWidget(self.move_stop_button)
        control_layout.addWidget(self.pid_button)
        control_layout.addWidget(self.stop_button)
        control_layout.addWidget(self.emergency_button)

        control_card.setLayout(control_layout)

        right_panel.addWidget(header_card)
        right_panel.addWidget(sensor_card)
        right_panel.addWidget(velocity_card)
        right_panel.addWidget(control_card)
        right_panel.addStretch()

        main_layout.addWidget(camera_panel, 3)
        main_layout.addLayout(right_panel, 2)

        self.setLayout(main_layout)

    def create_metric(self, name, value):
        label = QLabel()
        label.setText(
            f"""
            <div style='font-size:13px; color:#94a3b8;'>{name}</div>
            <div style='font-size:24px; font-weight:bold; color:#f8fafc;'>{value}</div>
            """
        )
        label.setAlignment(Qt.AlignCenter)
        label.setMinimumHeight(90)
        label.setStyleSheet("""
            QLabel {
                background-color: #020617;
                border-radius: 14px;
                padding: 10px;
            }
        """)
        return label

    def camera_callback(self, msg):
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            self.current_image = frame
        except Exception as e:
            rospy.logwarn("Kamera verisi okunamadı: %s", str(e))

    def clean_ranges(self, ranges):
        valid = []
        for r in ranges:
            if not math.isnan(r) and not math.isinf(r):
                valid.append(r)

        if len(valid) == 0:
            return 0.0

        return min(valid)

    def scan_callback(self, msg):
        ranges = msg.ranges
        n = len(ranges)

        front_ranges = ranges[0:20] + ranges[n-20:n]
        left_ranges = ranges[60:120]
        right_ranges = ranges[n-120:n-60]

        self.front_distance = self.clean_ranges(front_ranges)
        self.left_distance = self.clean_ranges(left_ranges)
        self.right_distance = self.clean_ranges(right_ranges)

    def cmd_callback(self, msg):
        self.linear_velocity = msg.linear.x
        self.angular_velocity = msg.angular.z

    def calculate_wheel_speeds(self):
        v = self.linear_velocity
        w = self.angular_velocity

        left_wheel = (v - (w * self.wheel_separation / 2.0)) / self.wheel_radius
        right_wheel = (v + (w * self.wheel_separation / 2.0)) / self.wheel_radius

        return left_wheel, right_wheel

    def update_ui(self):
        self.mode_label.setText(f"Aktif Mod: {self.active_mode}")

        self.front_label.setText(
            f"<div style='font-size:13px; color:#94a3b8;'>Front</div>"
            f"<div style='font-size:24px; font-weight:bold;'>{self.front_distance:.2f} m</div>"
        )

        self.left_label.setText(
            f"<div style='font-size:13px; color:#94a3b8;'>Left</div>"
            f"<div style='font-size:24px; font-weight:bold;'>{self.left_distance:.2f} m</div>"
        )

        self.right_label.setText(
            f"<div style='font-size:13px; color:#94a3b8;'>Right</div>"
            f"<div style='font-size:24px; font-weight:bold;'>{self.right_distance:.2f} m</div>"
        )

        left_wheel, right_wheel = self.calculate_wheel_speeds()

        self.linear_label.setText(
            f"<div style='font-size:13px; color:#94a3b8;'>Linear Velocity</div>"
            f"<div style='font-size:24px; font-weight:bold;'>{self.linear_velocity:.3f} m/s</div>"
        )

        self.angular_label.setText(
            f"<div style='font-size:13px; color:#94a3b8;'>Angular Velocity</div>"
            f"<div style='font-size:24px; font-weight:bold;'>{self.angular_velocity:.3f} rad/s</div>"
        )

        self.left_motor_label.setText(
            f"<div style='font-size:13px; color:#94a3b8;'>Left Wheel</div>"
            f"<div style='font-size:24px; font-weight:bold;'>{left_wheel:.2f} rad/s</div>"
        )

        self.right_motor_label.setText(
            f"<div style='font-size:13px; color:#94a3b8;'>Right Wheel</div>"
            f"<div style='font-size:24px; font-weight:bold;'>{right_wheel:.2f} rad/s</div>"
        )

        if self.current_image is not None:
            h, w, ch = self.current_image.shape
            bytes_per_line = ch * w

            qt_image = QImage(
                self.current_image.data,
                w,
                h,
                bytes_per_line,
                QImage.Format_RGB888
            )

            pixmap = QPixmap.fromImage(qt_image)
            pixmap = pixmap.scaled(
                self.camera_label.width(),
                self.camera_label.height(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )

            self.camera_label.setPixmap(pixmap)

    def start_process(self, launch_file, mode_name):
        self.stop_controller()

        try:
            self.controller_process = subprocess.Popen(
                ["roslaunch", "turtlebot_obstacle_pid", launch_file],
                preexec_fn=os.setsid
            )

            self.active_mode = mode_name
            self.status_label.setText(f"{mode_name} çalışıyor.")

        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Kontrolcü başlatılamadı:\n{str(e)}")

    def start_move_stop_rotate(self):
        self.start_process("move_stop_rotate.launch", "MOVE_STOP_ROTATE")

    def start_pid_controller(self):
        self.start_process("pid_controller.launch", "PID_CONTROLLER")

    def publish_zero_velocity(self):
        cmd = Twist()
        self.cmd_pub.publish(cmd)

    def stop_controller(self):
        if self.controller_process is not None:
            try:
                os.killpg(os.getpgid(self.controller_process.pid), signal.SIGTERM)
            except Exception:
                pass

            self.controller_process = None

        self.publish_zero_velocity()
        self.active_mode = "IDLE"
        self.status_label.setText("Kontrolcü durduruldu.")

    def emergency_stop(self):
        self.stop_controller()

        for _ in range(5):
            self.publish_zero_velocity()
            rospy.sleep(0.05)

        self.active_mode = "ACIL DURDURMA"
        self.status_label.setText("Acil durdurma komutu gönderildi.")

    def closeEvent(self, event):
        self.stop_controller()
        event.accept()


if __name__ == "__main__":
    import sys

    app = QApplication(sys.argv)
    window = TurtleBotYKI()
    window.show()
    sys.exit(app.exec_())