#!/usr/bin/env python3

import rospy
import math
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist


class MoveStopRotate:
    def __init__(self):
        rospy.init_node("move_stop_rotate_node")

        self.cmd_pub = rospy.Publisher("/cmd_vel", Twist, queue_size=10)
        rospy.Subscriber("/scan", LaserScan, self.scan_callback)

        self.front_distance = float("inf")
        self.left_distance = float("inf")
        self.right_distance = float("inf")

        self.safe_distance = 0.65
        self.forward_speed = 0.20
        self.rotate_speed = 0.60

        self.rate = rospy.Rate(10)

    def get_min_distance(self, ranges):
        valid_ranges = []

        for r in ranges:
            if not math.isnan(r) and not math.isinf(r):
                valid_ranges.append(r)

        if len(valid_ranges) == 0:
            return float("inf")

        return min(valid_ranges)

    def scan_callback(self, msg):
        ranges = msg.ranges
        n = len(ranges)

        # Ön bölge
        front_ranges = ranges[0:20] + ranges[n-20:n]

        # Sol bölge
        left_ranges = ranges[60:120]

        # Sağ bölge
        right_ranges = ranges[n-120:n-60]

        self.front_distance = self.get_min_distance(front_ranges)
        self.left_distance = self.get_min_distance(left_ranges)
        self.right_distance = self.get_min_distance(right_ranges)

    def run(self):
        while not rospy.is_shutdown():
            cmd = Twist()

            rospy.loginfo_throttle(
                1,
                "Front: %.2f | Left: %.2f | Right: %.2f"
                % (self.front_distance, self.left_distance, self.right_distance)
            )

            if self.front_distance == float("inf"):
                self.cmd_pub.publish(cmd)
                self.rate.sleep()
                continue

            # MOVE
            if self.front_distance > self.safe_distance:
                cmd.linear.x = self.forward_speed
                cmd.angular.z = 0.0

            # STOP + ROTATE
            else:
                cmd.linear.x = 0.0

                if self.left_distance > self.right_distance:
                    cmd.angular.z = self.rotate_speed
                else:
                    cmd.angular.z = -self.rotate_speed

            self.cmd_pub.publish(cmd)
            self.rate.sleep()


if __name__ == "__main__":
    try:
        robot = MoveStopRotate()
        robot.run()
    except rospy.ROSInterruptException:
        pass