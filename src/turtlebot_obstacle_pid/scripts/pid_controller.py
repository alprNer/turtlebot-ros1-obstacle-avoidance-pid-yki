#!/usr/bin/env python3

import rospy
import math
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist


class TurtleBotPIDController:
    def __init__(self):
        rospy.init_node("turtlebot_pid_controller")

        self.cmd_pub = rospy.Publisher("/cmd_vel", Twist, queue_size=10)
        rospy.Subscriber("/scan", LaserScan, self.scan_callback)

        # Mesafe ayarları
        self.stop_distance = 0.50          # Bu mesafeden yakınsa dur ve dön
        self.clear_distance = 0.80         # Ön taraf bu mesafeden büyük olunca tekrar ilerle
        self.slow_down_distance = 1.30     # Bu mesafeden itibaren PID ile yavaşla

        # Hız sınırları
        self.max_linear_speed = 0.25
        self.min_linear_speed = 0.04
        self.max_angular_speed = 0.55

        # Lineer hız PID katsayıları
        self.kp_linear = 0.45
        self.ki_linear = 0.00
        self.kd_linear = 0.06

        # PID değişkenleri
        self.previous_error = 0.0
        self.integral = 0.0
        self.previous_time = rospy.Time.now()

        # LiDAR mesafeleri
        self.front_distance = float("inf")
        self.left_distance = float("inf")
        self.right_distance = float("inf")

        # Durum makinesi
        self.mode = "PID_FORWARD"
        self.turn_direction = 0

        # Terminalde izleme için
        self.current_linear_speed = 0.0
        self.current_angular_speed = 0.0
        self.current_error = 0.0
        self.p_term = 0.0
        self.i_term = 0.0
        self.d_term = 0.0

        self.rate = rospy.Rate(10)

    def get_min_distance(self, ranges):
        valid_ranges = []

        for r in ranges:
            if not math.isnan(r) and not math.isinf(r):
                valid_ranges.append(r)

        if len(valid_ranges) == 0:
            return float("inf")

        return min(valid_ranges)

    def get_average_distance(self, ranges):
        valid_ranges = []

        for r in ranges:
            if not math.isnan(r) and not math.isinf(r):
                valid_ranges.append(r)

        if len(valid_ranges) == 0:
            return float("inf")

        return sum(valid_ranges) / len(valid_ranges)

    def clamp(self, value, min_value, max_value):
        return max(min_value, min(value, max_value))

    def scan_callback(self, msg):
        ranges = msg.ranges
        n = len(ranges)

        # Ön bölge daha dar tutuldu.
        # Ön taraf için minimum değer kullanıyoruz.
        front_ranges = ranges[0:15] + ranges[n-15:n]

        # Sağ ve sol için ortalama değer kullanıyoruz.
        # Böylece tek bir hatalı LiDAR ışını yön kararını bozmaz.
        left_ranges = ranges[45:120]
        right_ranges = ranges[n-120:n-45]

        self.front_distance = self.get_min_distance(front_ranges)
        self.left_distance = self.get_average_distance(left_ranges)
        self.right_distance = self.get_average_distance(right_ranges)

    def calculate_pid_linear_speed(self):
        current_time = rospy.Time.now()
        dt = (current_time - self.previous_time).to_sec()

        if dt <= 0.0:
            dt = 0.01

        error = self.front_distance - self.stop_distance

        self.integral += error * dt
        self.integral = self.clamp(self.integral, -1.0, 1.0)

        derivative = (error - self.previous_error) / dt

        self.p_term = self.kp_linear * error
        self.i_term = self.ki_linear * self.integral
        self.d_term = self.kd_linear * derivative

        output = self.p_term + self.i_term + self.d_term

        self.previous_error = error
        self.previous_time = current_time
        self.current_error = error

        if self.front_distance >= self.slow_down_distance:
            speed = self.max_linear_speed
        else:
            speed = self.clamp(output, self.min_linear_speed, self.max_linear_speed)

        return speed

    def choose_turn_direction(self):
        # 1  -> sola dön
        # -1 -> sağa dön
        if self.left_distance > self.right_distance:
            return 1
        else:
            return -1

    def update_mode(self):
        # Normal ilerlerken engel çok yaklaşırsa kaçış moduna geç
        if self.mode == "PID_FORWARD":
            if self.front_distance <= self.stop_distance:
                self.mode = "STOP_ROTATE"
                self.turn_direction = self.choose_turn_direction()

        # Kaçış modundayken ön taraf tamamen açılana kadar aynı yöne dön
        elif self.mode == "STOP_ROTATE":
            if self.front_distance >= self.clear_distance:
                self.mode = "PID_FORWARD"
                self.turn_direction = 0

    def run(self):
        while not rospy.is_shutdown():
            cmd = Twist()

            if self.front_distance == float("inf"):
                self.cmd_pub.publish(cmd)
                self.rate.sleep()
                continue

            self.update_mode()

            if self.mode == "PID_FORWARD":
                cmd.linear.x = self.calculate_pid_linear_speed()
                cmd.angular.z = 0.0

            elif self.mode == "STOP_ROTATE":
                cmd.linear.x = 0.0
                cmd.angular.z = self.turn_direction * self.max_angular_speed

            self.current_linear_speed = cmd.linear.x
            self.current_angular_speed = cmd.angular.z

            self.cmd_pub.publish(cmd)

            rospy.loginfo_throttle(
                0.5,
                "MODE: %s | Front: %.2f | Left(avg): %.2f | Right(avg): %.2f | "
                "TurnDir: %d | Linear: %.3f | Angular: %.3f | "
                "Error: %.3f | P: %.3f | I: %.3f | D: %.3f"
                % (
                    self.mode,
                    self.front_distance,
                    self.left_distance,
                    self.right_distance,
                    self.turn_direction,
                    self.current_linear_speed,
                    self.current_angular_speed,
                    self.current_error,
                    self.p_term,
                    self.i_term,
                    self.d_term
                )
            )

            self.rate.sleep()


if __name__ == "__main__":
    try:
        controller = TurtleBotPIDController()
        controller.run()
    except rospy.ROSInterruptException:
        pass