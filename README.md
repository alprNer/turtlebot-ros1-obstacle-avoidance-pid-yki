<div align="center">
  <a href="#türkçe-bölüm">Türkçe</a> | 
  <a href="#english-section">English</a>
</div>

---

<br />

<div align="center">
  <h1 align="center">TurtleBot3 ROS1 Engelden Kaçma, PID Kontrol ve Yer Kontrol İstasyonu</h1>

  <p align="center">
    Ubuntu 20.04, ROS Noetic, TurtleBot3 ve Gazebo Simülasyon Ortamında Otonom Mobil Robot Kontrolü
    <br />
    <br />
  </p>
</div>

<div align="center">
  <img src="https://img.shields.io/badge/ROS-Noetic-22314E?style=for-the-badge&logo=ros&logoColor=white" alt="ROS Noetic">
  <img src="https://img.shields.io/badge/Ubuntu-20.04-E95420?style=for-the-badge&logo=ubuntu&logoColor=white" alt="Ubuntu 20.04">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3">
  <img src="https://img.shields.io/badge/Gazebo-Simulation-lightgrey?style=for-the-badge" alt="Gazebo">
  <img src="https://img.shields.io/badge/TurtleBot3-Waffle%20Pi-2EA44F?style=for-the-badge" alt="TurtleBot3">
</div>

<br />

---

# Türkçe Bölüm

<details>
  <summary>📝 İçindekiler</summary>
  <ol>
    <li><a href="#proje-hakkında">Proje Hakkında</a></li>
    <li><a href="#proje-özellikleri">Proje Özellikleri</a></li>
    <li><a href="#sistem-mimarisi">Sistem Mimarisi</a></li>
    <li><a href="#kullanılan-ros-topicleri">Kullanılan ROS Topicleri</a></li>
    <li><a href="#klasör-yapısı">Klasör Yapısı</a></li>
    <li><a href="#gereksinimler">Gereksinimler</a></li>
    <li><a href="#kurulum-ve-derleme">Kurulum ve Derleme</a></li>
    <li><a href="#çalıştırma">Çalıştırma</a></li>
    <li><a href="#move-stop-rotate-algoritması">Move-Stop-Rotate Algoritması</a></li>
    <li><a href="#pid-kontrol-algoritması">PID Kontrol Algoritması</a></li>
    <li><a href="#yer-kontrol-istasyonu-yki">Yer Kontrol İstasyonu</a></li>
    <li><a href="#güvenlik-davranışı">Güvenlik Davranışı</a></li>
  </ol>
</details>

---

## Proje Hakkında

Bu proje, **Ubuntu 20.04**, **ROS Noetic**, **TurtleBot3** ve **Gazebo** simülasyon ortamı kullanılarak geliştirilmiş bir otonom mobil robot kontrol uygulamasıdır.

Proje kapsamında TurtleBot3 robotu için iki farklı otonom hareket davranışı geliştirilmiştir:

1. **Move-Stop-Rotate engelden kaçınma davranışı**
2. **PID tabanlı mesafeye bağlı hız kontrolü**

Bunlara ek olarak, robotun kamera görüntüsünü, LiDAR verilerini, hız bilgilerini ve kontrol modlarını takip edebilmek için modern arayüze sahip bir **PyQt5 tabanlı Yer Kontrol İstasyonu (YKİ)** geliştirilmiştir.

Bu proje, ROS1 üzerinde temel otonom navigasyon, sensör verisi işleme, hız kontrolü, PID mantığı ve kullanıcı arayüzü geliştirme konularını bir araya getirmektedir.

---

## Proje Özellikleri

Bu proje aşağıdaki temel özellikleri içerir:

- TurtleBot3 Waffle Pi ile Gazebo simülasyonu
- LiDAR verisi kullanarak engel algılama
- Move-Stop-Rotate tabanlı engelden kaçınma
- PID tabanlı doğrusal hız kontrolü
- Engel mesafesine göre hız azaltma
- Engel çok yakınsa durma ve daha güvenli yöne dönme
- Kamera görüntüsünü YKİ üzerinden izleme
- Ön, sol ve sağ LiDAR mesafelerini görüntüleme
- Linear velocity ve angular velocity değerlerini görüntüleme
- Tahmini sağ ve sol teker hızlarını görüntüleme
- YKİ üzerinden algoritma seçimi
- Durdurma ve acil durdurma komutları

---

## Sistem Mimarisi

Proje, ROS topicleri üzerinden haberleşen üç ana Python node yapısından oluşur:

```text
TurtleBot3 Waffle Pi
        |
        |-- /scan
        |       └── LiDAR mesafe verileri
        |
        |-- /camera/rgb/image_raw
        |       └── Kamera görüntüsü
        |
        |-- /cmd_vel
                └── Doğrusal ve açısal hız komutları
```

Kontrol node yapısı:

```text
move_stop_rotate.py
        └── Kural tabanlı engelden kaçınma davranışı

pid_controller.py
        └── PID tabanlı mesafeye bağlı hız kontrolü

yki_node.py
        └── PyQt5 tabanlı Yer Kontrol İstasyonu
```

---

## Kullanılan ROS Topicleri

| Topic Adı | Mesaj Tipi | Açıklama |
| :--- | :--- | :--- |
| `/scan` | `sensor_msgs/LaserScan` | TurtleBot3 LiDAR sensöründen gelen mesafe verileri |
| `/cmd_vel` | `geometry_msgs/Twist` | Robota gönderilen doğrusal ve açısal hız komutları |
| `/camera/rgb/image_raw` | `sensor_msgs/Image` | TurtleBot3 Waffle Pi kamera görüntüsü |

---

## Klasör Yapısı

Projenin temel klasör yapısı aşağıdaki gibidir:

```text
catkin_ws/
├── src/
│   └── turtlebot_obstacle_pid/
│       ├── launch/
│       │   ├── move_stop_rotate.launch
│       │   ├── pid_controller.launch
│       │   └── yki.launch
│       │
│       ├── scripts/
│       │   ├── move_stop_rotate.py
│       │   ├── pid_controller.py
│       │   └── yki_node.py
│       │
│       ├── CMakeLists.txt
│       ├── package.xml
│       └── README.md
│
├── .gitignore
└── README.md
```

---

## Gereksinimler

Bu proje aşağıdaki ortam ve paketler ile geliştirilmiştir:

- Ubuntu 20.04
- ROS Noetic
- TurtleBot3
- Gazebo
- Python 3
- PyQt5
- OpenCV
- cv_bridge

Gerekli ek paketleri kurmak için:

```bash
sudo apt update
sudo apt install python3-pyqt5 python3-opencv ros-noetic-cv-bridge
```

TurtleBot3 paketlerinin sistemde kurulu olması gerekir.

---

## Kurulum ve Derleme

Projeyi bilgisayarınıza indirmek için:

```bash
cd ~
git clone https://github.com/alprNer/turtlebot-ros1-obstacle-avoidance-pid-yki.git catkin_ws
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

Eğer mevcut bir `catkin_ws` çalışma alanınız varsa, paketi `src` klasörü içine klonlayabilirsiniz:

```bash
cd ~/catkin_ws/src
git clone https://github.com/alprNer/turtlebot-ros1-obstacle-avoidance-pid-yki.git
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

---

## Çalıştırma

Bu projede kamera görüntüsü kullanıldığı için TurtleBot3 modeli olarak **waffle_pi** tercih edilmiştir.

Gazebo simülasyonunu başlatmak için:

```bash
export TURTLEBOT3_MODEL=waffle_pi
roslaunch turtlebot3_gazebo turtlebot3_world.launch
```

---

### Move-Stop-Rotate Davranışını Çalıştırma

Yeni bir terminal açın ve aşağıdaki komutları çalıştırın:

```bash
cd ~/catkin_ws
source devel/setup.bash
roslaunch turtlebot_obstacle_pid move_stop_rotate.launch
```

---

### PID Kontrolcüyü Çalıştırma

Yeni bir terminal açın ve aşağıdaki komutları çalıştırın:

```bash
cd ~/catkin_ws
source devel/setup.bash
roslaunch turtlebot_obstacle_pid pid_controller.launch
```

---

### Yer Kontrol İstasyonunu Çalıştırma

Önce Gazebo simülasyonunu başlatın. Ardından yeni bir terminalde:

```bash
cd ~/catkin_ws
source devel/setup.bash
roslaunch turtlebot_obstacle_pid yki.launch
```

YKİ üzerinden aşağıdaki modlar seçilebilir:

```text
Move-Stop-Rotate Mode
PID Controller Mode
Stop
Emergency Stop
```

---

## Move-Stop-Rotate Algoritması

Move-Stop-Rotate algoritması, robotun LiDAR verilerine göre basit ve kural tabanlı şekilde engelden kaçmasını sağlar.

Algoritmanın temel davranışı:

```text
İleri Git → Engel Algıla → Dur → Daha Güvenli Yöne Dön → Tekrar İleri Git
```

Karar mantığı:

```text
Eğer ön mesafe güvenli ise:
    Robot ileri hareket eder.

Eğer ön mesafe güvenli değilse:
    Robot durur.
    Sol ve sağ mesafeler karşılaştırılır.
    Daha boş olan yöne doğru dönüş yapılır.
```

Bu algoritma, temel engelden kaçınma görevleri için sade ve anlaşılır bir kontrol yapısı sunar.

---

## PID Kontrol Algoritması

PID kontrol algoritmasında robotun önündeki engel mesafesi LiDAR sensörü ile sürekli ölçülür. Robot, engele olan mesafesine göre doğrusal hızını otomatik olarak ayarlar.

Temel davranış:

```text
Engel Uzakta       → Daha yüksek hız
Engel Yaklaşıyor   → PID ile azaltılmış hız
Engel Çok Yakında  → Dur ve güvenli yöne dön
```

PID hata hesabı:

```text
error = front_distance - stop_distance
```

PID çıkışı:

```text
output = Kp * error + Ki * integral + Kd * derivative
```

Bu çıkış değeri robotun doğrusal hızını belirlemek için kullanılır.

Robot engele yaklaştıkça hata değeri azalır ve buna bağlı olarak doğrusal hız düşer. Engel kritik mesafenin altına indiğinde robot ileri hareketi durdurur ve ön taraf tekrar güvenli hale gelene kadar daha uygun yöne döner.

PID kontrolcüde ayrıca dönüş yönünün sürekli değişmesini önlemek için kaçış modunda dönüş yönü kilitlenmiştir. Böylece robot engel önünde sağ-sol kararsızlığı yaşamadan tek bir yöne dönerek yolunu açar.

---

## Yer Kontrol İstasyonu YKİ

Bu projede PyQt5 kullanılarak modern bir Yer Kontrol İstasyonu geliştirilmiştir.

YKİ arayüzü üzerinden robotun anlık durumu takip edilebilir ve kontrol modları seçilebilir.

YKİ özellikleri:

- Canlı kamera görüntüsü
- Ön LiDAR mesafesi
- Sol LiDAR mesafesi
- Sağ LiDAR mesafesi
- Doğrusal hız bilgisi
- Açısal hız bilgisi
- Tahmini sol teker hızı
- Tahmini sağ teker hızı
- Move-Stop-Rotate başlatma butonu
- PID Controller başlatma butonu
- Kontrolü durdurma butonu
- Acil durdurma butonu

Teker hızları, `/cmd_vel` topicinden alınan doğrusal ve açısal hız değerleri kullanılarak yaklaşık olarak hesaplanır.

---

## Güvenlik Davranışı

Yer Kontrol İstasyonu üzerinde acil durdurma butonu bulunmaktadır.

Acil durdurma komutu verildiğinde robota sıfır hız komutu gönderilir:

```text
linear.x = 0.0
angular.z = 0.0
```

Bu komut birkaç kez yayınlanarak robotun güvenli şekilde durması sağlanır.

---

## Paket Adı

```text
turtlebot_obstacle_pid
```

---

## Launch Dosyaları

```text
move_stop_rotate.launch
pid_controller.launch
yki.launch
```

---

## Python Scriptleri

```text
move_stop_rotate.py
pid_controller.py
yki_node.py
```

---

<div align="center">
  <p><b>Alperen</b></p>
  <p>
    <a href="https://github.com/alprNer">
      <img src="https://img.shields.io/badge/GitHub-Profilim-black?style=flat-square&logo=github" alt="GitHub">
    </a>
  </p>
</div>

<br />
<br />
<br />

---

<div align="center">
  <h1 id="english-section">English Section</h1>
</div>

---

<br />

<div align="center">
  <h1 align="center">TurtleBot3 ROS1 Obstacle Avoidance, PID Control and Ground Control Station</h1>

  <p align="center">
    Autonomous Mobile Robot Control Using Ubuntu 20.04, ROS Noetic, TurtleBot3 and Gazebo Simulation Environment
    <br />
    <br />
  </p>
</div>

<div align="center">
  <img src="https://img.shields.io/badge/ROS-Noetic-22314E?style=for-the-badge&logo=ros&logoColor=white" alt="ROS Noetic">
  <img src="https://img.shields.io/badge/Ubuntu-20.04-E95420?style=for-the-badge&logo=ubuntu&logoColor=white" alt="Ubuntu 20.04">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3">
  <img src="https://img.shields.io/badge/Gazebo-Simulation-lightgrey?style=for-the-badge" alt="Gazebo">
  <img src="https://img.shields.io/badge/TurtleBot3-Waffle%20Pi-2EA44F?style=for-the-badge" alt="TurtleBot3">
</div>

<br />

<details>
  <summary>📝 Table of Contents</summary>
  <ol>
    <li><a href="#about-the-project">About the Project</a></li>
    <li><a href="#project-features">Project Features</a></li>
    <li><a href="#system-architecture">System Architecture</a></li>
    <li><a href="#ros-topics-used">ROS Topics Used</a></li>
    <li><a href="#repository-structure">Repository Structure</a></li>
    <li><a href="#requirements">Requirements</a></li>
    <li><a href="#installation-and-build">Installation and Build</a></li>
    <li><a href="#running-the-project">Running the Project</a></li>
    <li><a href="#move-stop-rotate-algorithm">Move-Stop-Rotate Algorithm</a></li>
    <li><a href="#pid-control-algorithm">PID Control Algorithm</a></li>
    <li><a href="#ground-control-station">Ground Control Station</a></li>
    <li><a href="#safety-behavior">Safety Behavior</a></li>
  </ol>
</details>

---

## About the Project

This project is an autonomous mobile robot control application developed using **Ubuntu 20.04**, **ROS Noetic**, **TurtleBot3** and **Gazebo** simulation environment.

Within the scope of this project, two different autonomous motion behaviors were developed for TurtleBot3:

1. **Move-Stop-Rotate obstacle avoidance behavior**
2. **PID-based velocity control according to obstacle distance**

In addition, a modern **PyQt5-based Ground Control Station** was developed to monitor the robot camera, LiDAR data, velocity information and control modes.

This project combines basic autonomous navigation, sensor data processing, velocity control, PID logic and graphical user interface development on ROS1.

---

## Project Features

This project includes the following main features:

- TurtleBot3 Waffle Pi simulation in Gazebo
- Obstacle detection using LiDAR data
- Move-Stop-Rotate based obstacle avoidance
- PID-based linear velocity control
- Velocity reduction according to obstacle distance
- Stop and rotate behavior when the obstacle is too close
- Camera monitoring through the Ground Control Station
- Front, left and right LiDAR distance monitoring
- Linear velocity and angular velocity monitoring
- Estimated left and right wheel speed monitoring
- Control mode selection from the Ground Control Station
- Stop and emergency stop commands

---

## System Architecture

The project consists of three main Python nodes communicating through ROS topics:

```text
TurtleBot3 Waffle Pi
        |
        |-- /scan
        |       └── LiDAR distance data
        |
        |-- /camera/rgb/image_raw
        |       └── Camera image stream
        |
        |-- /cmd_vel
                └── Linear and angular velocity commands
```

Control node structure:

```text
move_stop_rotate.py
        └── Rule-based obstacle avoidance behavior

pid_controller.py
        └── PID-based velocity control according to obstacle distance

yki_node.py
        └── PyQt5-based Ground Control Station
```

---

## ROS Topics Used

| Topic Name | Message Type | Description |
| :--- | :--- | :--- |
| `/scan` | `sensor_msgs/LaserScan` | Distance data from TurtleBot3 LiDAR sensor |
| `/cmd_vel` | `geometry_msgs/Twist` | Linear and angular velocity commands sent to the robot |
| `/camera/rgb/image_raw` | `sensor_msgs/Image` | TurtleBot3 Waffle Pi camera image stream |

---

## Repository Structure

The basic repository structure is shown below:

```text
catkin_ws/
├── src/
│   └── turtlebot_obstacle_pid/
│       ├── launch/
│       │   ├── move_stop_rotate.launch
│       │   ├── pid_controller.launch
│       │   └── yki.launch
│       │
│       ├── scripts/
│       │   ├── move_stop_rotate.py
│       │   ├── pid_controller.py
│       │   └── yki_node.py
│       │
│       ├── CMakeLists.txt
│       ├── package.xml
│       └── README.md
│
├── .gitignore
└── README.md
```

---

## Requirements

This project was developed with the following environment and packages:

- Ubuntu 20.04
- ROS Noetic
- TurtleBot3
- Gazebo
- Python 3
- PyQt5
- OpenCV
- cv_bridge

Install the required additional packages:

```bash
sudo apt update
sudo apt install python3-pyqt5 python3-opencv ros-noetic-cv-bridge
```

TurtleBot3 packages should also be installed on your system.

---

## Installation and Build

Clone the repository to your computer:

```bash
cd ~
git clone https://github.com/alprNer/turtlebot-ros1-obstacle-avoidance-pid-yki.git catkin_ws
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

If you already have an existing `catkin_ws` workspace, you can clone the package into the `src` directory:

```bash
cd ~/catkin_ws/src
git clone https://github.com/alprNer/turtlebot-ros1-obstacle-avoidance-pid-yki.git
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

---

## Running the Project

Since this project uses camera monitoring, **TurtleBot3 Waffle Pi** is preferred as the robot model.

Start the Gazebo simulation:

```bash
export TURTLEBOT3_MODEL=waffle_pi
roslaunch turtlebot3_gazebo turtlebot3_world.launch
```

---

### Run Move-Stop-Rotate Behavior

Open a new terminal and run:

```bash
cd ~/catkin_ws
source devel/setup.bash
roslaunch turtlebot_obstacle_pid move_stop_rotate.launch
```

---

### Run PID Controller

Open a new terminal and run:

```bash
cd ~/catkin_ws
source devel/setup.bash
roslaunch turtlebot_obstacle_pid pid_controller.launch
```

---

### Run Ground Control Station

First, start the Gazebo simulation. Then run the following command in a new terminal:

```bash
cd ~/catkin_ws
source devel/setup.bash
roslaunch turtlebot_obstacle_pid yki.launch
```

The following modes can be selected from the Ground Control Station:

```text
Move-Stop-Rotate Mode
PID Controller Mode
Stop
Emergency Stop
```

---

## Move-Stop-Rotate Algorithm

The Move-Stop-Rotate algorithm allows the robot to avoid obstacles using simple rule-based LiDAR processing.

Basic behavior:

```text
Move Forward → Detect Obstacle → Stop → Rotate Toward Safer Direction → Move Forward Again
```

Decision logic:

```text
If the front distance is safe:
    The robot moves forward.

If the front distance is not safe:
    The robot stops.
    Left and right distances are compared.
    The robot rotates toward the safer side.
```

This algorithm provides a simple and understandable control structure for basic obstacle avoidance tasks.

---

## PID Control Algorithm

In the PID control algorithm, the obstacle distance in front of the robot is continuously measured using the LiDAR sensor. The robot automatically adjusts its linear velocity according to the obstacle distance.

Basic behavior:

```text
Obstacle Far       → Higher speed
Obstacle Approaching → Reduced speed with PID
Obstacle Too Close → Stop and rotate toward a safer direction
```

PID error calculation:

```text
error = front_distance - stop_distance
```

PID output:

```text
output = Kp * error + Ki * integral + Kd * derivative
```

This output value is used to determine the robot's linear velocity.

As the robot approaches an obstacle, the error value decreases and the linear velocity is reduced accordingly. When the obstacle distance falls below the safety threshold, the robot stops moving forward and rotates until the path becomes safe again.

In the PID controller, the turning direction is locked during avoidance mode to prevent unstable left-right oscillations. This allows the robot to rotate consistently in one direction until the front path is clear.

---

## Ground Control Station

A modern Ground Control Station was developed using PyQt5.

The interface allows the user to monitor the robot status in real time and select control modes.

Ground Control Station features:

- Live camera view
- Front LiDAR distance
- Left LiDAR distance
- Right LiDAR distance
- Linear velocity information
- Angular velocity information
- Estimated left wheel speed
- Estimated right wheel speed
- Move-Stop-Rotate start button
- PID Controller start button
- Stop button
- Emergency stop button

Wheel speeds are approximately calculated using linear and angular velocity values received from the `/cmd_vel` topic.

---

## Safety Behavior

The Ground Control Station includes an emergency stop button.

When the emergency stop command is triggered, a zero velocity command is sent to the robot:

```text
linear.x = 0.0
angular.z = 0.0
```

This command is published multiple times to ensure that the robot stops safely.

---

## Package Name

```text
turtlebot_obstacle_pid
```

---

## Launch Files

```text
move_stop_rotate.launch
pid_controller.launch
yki.launch
```

---

## Python Scripts

```text
move_stop_rotate.py
pid_controller.py
yki_node.py
```

---

<div align="center">
  <p><b>Alperen</b></p>
  <p>
    <a href="https://github.com/alprNer">
      <img src="https://img.shields.io/badge/GitHub-My%20Profile-black?style=flat-square&logo=github" alt="GitHub">
    </a>
  </p>
</div>

---

## License

This project was developed for educational and simulation purposes.
