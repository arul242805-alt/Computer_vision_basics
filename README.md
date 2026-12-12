Project Abstract: Smart Gesture-Controlled Virtual Mouse and Tab Switcher
Overview
The "Smart Gesture-Controlled Virtual Mouse" is an AI-powered computer vision application designed to provide a touchless, intuitive human-computer interaction experience. By utilizing a standard webcam, the system tracks hand movements in real-time, allowing users to control their computer's cursor, perform mouse clicks, and navigate open windows without the need for physical hardware like a traditional mouse or keyboard.

Core Technologies
The project is built using Python, leveraging OpenCV for real-time video capture and MediaPipe for advanced, highly accurate hand-tracking and landmark detection. The system translates spatial hand gestures into operating system commands using PyAutoGUI, ensuring smooth cursor movement and system control.

Key Features

Cursor Movement: Users can control the mouse cursor smoothly by simply keeping their hand open (tracking the palm center for maximum stability).

Left Click: A natural pinch gesture (bringing the index finger and thumb together) simulates a single left click.

Task View (Tab Switching): Flashing a "Peace Sign" (raising only the index and middle fingers) triggers the Windows Task View (Win + Tab). This allows the user to view all open applications and select the desired window effortlessly
