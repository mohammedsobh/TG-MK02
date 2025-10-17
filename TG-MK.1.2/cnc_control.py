
import hal
import time
import subprocess
import os
from Parametrs import work_order_instance as param


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class CNCController:
    def __init__(self):
        # Clear HAL component
        try:
            result = subprocess.run(["halcmd", "unload", "all"], check=True, text=True, capture_output=True)
            print("HAL components unloaded successfully.")
            print(result.stdout)
            result = subprocess.run(["halcmd", "unload", "all"], check=True, text=True, capture_output=True)
            print("HAL components unloaded successfully.")
            print(result.stdout)
        except subprocess.CalledProcessError as e:
            print("Error unloading HAL components:")
            print(e.stderr)
        time.sleep(0.5)
        # Load HAL file
        self.load_hal_file(os.path.join(BASE_DIR, "Setting", "Setting", "cnc_control.hal"))
        # Create HAL component
        self.comp = hal.component("cnc_control")
        self.comp.newpin("X-PPM", hal.HAL_FLOAT, hal.HAL_OUT)  # X-Position command output
        self.comp.newpin("X-PPM-fb", hal.HAL_FLOAT, hal.HAL_IN)  # X-Position feedback output
        self.comp.newpin("X-EN_DES", hal.HAL_BIT, hal.HAL_OUT)  # X-Enable/desable
        self.comp.newpin("Y-PPM", hal.HAL_FLOAT, hal.HAL_OUT)  # Y-Position command output
        self.comp.newpin("Y-PPM-fb", hal.HAL_FLOAT, hal.HAL_IN)  # Y-Position feedback output
        self.comp.newpin("Y-EN_DES", hal.HAL_BIT, hal.HAL_OUT)  # Y-Enable/desable
        self.comp.newpin("Z-PPM", hal.HAL_FLOAT, hal.HAL_OUT)  # Z-Position command output
        self.comp.newpin("Z-PPM-fb", hal.HAL_FLOAT, hal.HAL_IN)  # Z-Position feedback output
        self.comp.newpin("Z-EN_DES", hal.HAL_BIT, hal.HAL_OUT)  # Z-Enable/desable
        self.comp.newpin("PenControl", hal.HAL_BIT, hal.HAL_OUT)  # Pen control signal
        self.comp.newpin("PenDuty", hal.HAL_FLOAT, hal.HAL_OUT)  # Pen control signal
        self.comp.newpin("X-Limit-Switch", hal.HAL_BIT, hal.HAL_IN)  # X-Limit-Switch  signal
        self.comp.newpin("Y-Limit-Switch", hal.HAL_BIT, hal.HAL_IN)  # Y-Limit-Switch  signal
        self.comp.ready()

        subprocess.run(["halcmd", "net", "x-pos-cmd", "cnc_control.X-PPM", "=>", "stepgen.0.position-cmd"])
        subprocess.run(["halcmd", "net", "x-pos-fb", "stepgen.0.position-fb", "=>", "cnc_control.X-PPM-fb"])
        subprocess.run(["halcmd", "net", "x-en-des", "cnc_control.X-EN_DES", "=>", "stepgen.0.enable"])
        subprocess.run(["halcmd", "net", "y-pos-cmd", "cnc_control.Y-PPM", "=>", "stepgen.1.position-cmd"])
        subprocess.run(["halcmd", "net", "y-pos-fb", "stepgen.1.position-fb", "=>", "cnc_control.Y-PPM-fb"])
        subprocess.run(["halcmd", "net", "y-en-des", "cnc_control.Y-EN_DES", "=>", "stepgen.1.enable"])
        subprocess.run(["halcmd", "net", "z-pos-cmd", "cnc_control.Z-PPM", "=>", "stepgen.2.position-cmd"])
        subprocess.run(["halcmd", "net", "z-pos-fb", "stepgen.2.position-fb", "=>", "cnc_control.Z-PPM-fb"])
        subprocess.run(["halcmd", "net", "z-en-des", "cnc_control.Z-EN_DES", "=>", "stepgen.2.enable"])
        subprocess.run(["halcmd", "net", "PenControl", "cnc_control.PenControl", "=>", "pwmgen.0.enable"])
        subprocess.run(["halcmd", "net", "PenDuty", "cnc_control.PenDuty", "=>", "pwmgen.0.value"])
        subprocess.run(["halcmd", "net", "XLS", "cnc_control.X-Limit-Switch", "<=", "parport.0.pin-15-in-not"])
        subprocess.run(["halcmd", "net", "YLS", "cnc_control.Y-Limit-Switch", "<=", "parport.0.pin-12-in-not"])

        self.MotorControl = self.Motor_Control(self)
        self.PenControl = self.Pen_Control(self)
        self.SwitchSignal = self.Switsh_Signal(self)


    def load_hal_file(self, file_path):

        subprocess.run(["halcmd", "-f", file_path])
        print("hal file loaded")

    class Motor_Control:
        def __init__(self, cnc_control):
            self.CNC = cnc_control

            self.current_x_pos = 0.0
            self.current_y_pos = 0.0
            self.current_z_pos = 0.0


        def move_motor(self, x_des, y_des, z_des):
            self.CNC.comp["X-PPM"] = x_des * param.X_Coordinat # Set position command
            self.CNC.comp["Y-PPM"] = y_des * param.Y_Coordinat  # Set position command
            self.CNC.comp["Z-PPM"] = z_des * param.R_Coordinat  # Set position command
            print(param.R_Coordinat)
            while abs(self.CNC.comp["X-PPM-fb"] - (x_des * param.X_Coordinat)) > 0.01 or abs(
                    self.CNC.comp["Y-PPM-fb"] - (y_des * param.Y_Coordinat)) > 0.01 or abs(
                    self.CNC.comp["Z-PPM-fb"] - (z_des * param.R_Coordinat)) > 0.01:  # Tolerance for position match
                time.sleep(0.01)
                self.current_x_pos = self.CNC.comp["X-PPM-fb"]/param.X_Coordinat
                self.current_y_pos = self.CNC.comp["Y-PPM-fb"]/param.Y_Coordinat
                self.current_z_pos = self.CNC.comp["Z-PPM-fb"]/param.R_Coordinat


        def set_speed(self, speed, motor):
            if motor == 'X':
                hal.set_p("stepgen.0.maxvel", str(speed))
            if motor == 'Y':
                hal.set_p("stepgen.1.maxvel", str(speed))
            if motor == 'Z':
                hal.set_p("stepgen.2.maxvel", str(speed))

        def set_accelration(self, acc, motor):
            if motor == 'X':
                hal.set_p("stepgen.0.maxaccel", str(acc))
            if motor == 'Y':
                hal.set_p("stepgen.1.maxaccel", str(acc))
            if motor == 'Z':
                hal.set_p("stepgen.2.maxaccel", str(acc))

        def motor_en_des(self, signal, motor):
            if motor == 'X':
                self.CNC.comp["X-EN_DES"] = signal
            if motor == 'Y':
                self.CNC.comp["Y-EN_DES"] = signal
            if motor == 'Z':
                self.CNC.comp["Z-EN_DES"] = signal

    class Pen_Control:
        def __init__(self, cnc_control):
            self.CNC = cnc_control

        def pen_control(self, signal):
            self.CNC.comp["PenControl"] = signal

        def pen_duty(self, duty_value):
            self.CNC.comp["PenDuty"] = (duty_value/100)

    class Switsh_Signal:
        def __init__(self, cnc_control):
            self.CNC = cnc_control

        def x_switch_signal(self):
            return self.CNC.comp["X-Limit-Switch"]

        def y_switch_signal(self):
            return self.CNC.comp["Y-Limit-Switch"]


if __name__ == "__main__":
    cnc = CNCController()
    cnc.MotorControl.motor_en_des(True, 'X')
    cnc.MotorControl.motor_en_des(True, 'Y')
    cnc.MotorControl.motor_en_des(True, 'Z')

    # Move the motor 100 steps forward and backward

    cnc.MotorControl.move_motor(-135, -60, 360)  # Move 100 steps forward


