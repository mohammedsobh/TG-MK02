import sys
import time
import math
import threading
import os
from Gcode import CNCGCode as GcodeParameters
from Gcode import GCodeControl as GCC
from Gcode import GCodeEncoder as GCE
from MessageBox import MessageBox as mssg
from Setting.initialization import Initialization as Inial
from Parametrs import work_order_instance as param
from PyQt5.QtCore import QThread
from cnc_control import CNCController
from PyQt5.QtGui import QDoubleValidator
from PyQt5.QtWidgets import QMainWindow, QApplication, QFileDialog
from Ui_Main import Ui_MainWindow



# Hardware Controllers
param.RunningGcode = GcodeParameters()
cnc = CNCController()
Pen = cnc.PenControl
Motors = cnc.MotorControl
SwitchStatus = cnc.SwitchSignal
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Threading Controls
lock = threading.Lock()
running = True  # Flag to control thread termination
PenStatus = False
Start = False

class ViewCoordinators(QThread):
    def __init__(self, ui_instance):
        super().__init__()
        self.ui_instance = ui_instance  # Direct reference to UI

    def run(self):
        global running

        while running:
            MachinXPos = Motors.current_x_pos - param.XHomeLocation
            MachinYPos = Motors.current_y_pos - param.YHomeLocation
            MachinZPos = Motors.current_z_pos - param.ZHomeLocation
            WorkText = f"{param.XCurrentLocation - param.XHomeLocation:.2f},{param.YCurrentLocation - param.YHomeLocation:.2f},{param.ZCurrentLocation - param.ZHomeLocation:.2f}"
            MachinText = f"{MachinXPos:.2f},{MachinYPos:.2f},{MachinZPos:.2f}"
            self.ui_instance.ui.label_18.setText(WorkText)
            self.ui_instance.ui.label_17.setText(MachinText)

class Controller(QThread):
    def __init__(self, ui_instance):
        super().__init__()
        self.ui_instance = ui_instance  # Direct reference to UI

    def run(self):
        global running


        while running:
            g_code_control = GCC()

            while param.ChareIndex <= len(param.OrderLine):
                if param.StartPauseStop_Buff == 1:

                    with open(param.ChFilePath, "r") as file:
                        lines = file.readlines()[param.FileLinesCounter:]  # Skip the first line
                        for line in lines:
                            param.charFileGLine = line
                            param.RunningGcode = GCE.encode(line)
                            if param.RunningGcode.command == 'G':
                                if param.RunningGcode.commandValue == 1:
                                    Motors.set_speed(param.Write_Speed,'X')
                                    Motors.set_speed(param.Write_Speed, 'Y')
                                    Motors.set_speed(param.W_R_Speed, 'Z')
                                    Motors.set_accelration(param.Write_Acc, 'X')
                                    Motors.set_accelration(param.Write_Acc, 'Y')
                                    Motors.set_accelration(param.W_R_Acc, 'Z')
                                    Pen.pen_control(True)
                                    time.sleep(0.1)
                                else:
                                    Pen.pen_control(False)
                                    Motors.set_speed(param.Feed_Speed, 'X')
                                    Motors.set_speed(param.Feed_Speed, 'Y')
                                    Motors.set_speed(param.R_Speed, 'Z')
                                    Motors.set_accelration(param.Feed_Acc, 'X')
                                    Motors.set_accelration(param.Feed_Acc, 'Y')
                                    Motors.set_accelration(param.R_Acc, 'Z')

                                if param.RunningGcode.commandValue == 28:
                                    param.RunningGcode.xValue += param.Char_Space
                                    if param.V_H_Buff:
                                        param.ArcAngle = param.RunningGcode.xValue * 360
                                        param.RunningGcode.zValue = param.ArcAngle / param.FlangeCircumference
                                        param.ZCurrentLocation += param.RunningGcode.zValue
                                        param.XCurrentLocation = param.XTempLocation

                                    else:
                                        param.XCurrentLocation = param.XTempLocation + param.RunningGcode.xValue
                                    param.YCurrentLocation = param.YTempLocation + param.RunningGcode.yValue
                                else:
                                    param.XCurrentLocation = param.XTempLocation + param.RunningGcode.xValue
                                    param.YCurrentLocation = param.YTempLocation - param.RunningGcode.yValue

                            param.Current_state["positions"]["XCurrentLocation"] = param.RunningGcode.xValue
                            param.Current_state["positions"]["YCurrentLocation"] = param.RunningGcode.yValue
                            param.Current_state["positions"]["ZCurrentLocation"] = param.ZCurrentLocation
                            param.Current_state["charfile"]["LineIndex"] = param.LineIndex
                            Inial.save_runtime_state(param.Current_state)
                            print(param.XCurrentLocation, param.YCurrentLocation, param.ZCurrentLocation)
                            Motors.move_motor(param.XCurrentLocation, param.YCurrentLocation, param.ZCurrentLocation)
                            param.FileLinesCounter += 1
                            param.Current_state["charfile"]["LineCounter"] = param.FileLinesCounter
                            Inial.save_runtime_state(param.Current_state)
                            if param.StartPauseStop_Buff != 1:
                                break

                    if param.StartPauseStop_Buff == 1:
                        param.StartPauseStop_Buff = 3
                        time.sleep(param.ChareTime)
                        param.FileLinesCounter = 0
                        param.ChFilePath = ""
                        param.ChareIndex += 1
                elif param.StartPauseStop_Buff == 3:

                    # Call the new_char method on the instance
                    if param.ChareIndex < len(param.OrderLine):
                        while str(param.OrderLine[param.ChareIndex]) == '\n' and param.ChareIndex < len(param.OrderLine):  # Handle newlines
                            param.LineIndex += 1
                            param.RunningGcode = GCE.encode(g_code_control.new_line())
                            self.ui_instance.WorkingHome(param.RunningGcode.xValue, param.RunningGcode.yValue)
                            param.ChareIndex += 1


                        self.ui_instance.ui.label_37.setText(str(param.OrderLine[param.ChareIndex]))

                        g_temp = g_code_control.new_char(param.OrderLine[param.ChareIndex])
                        param.RunningGcode = GCE.encode(g_temp)
                        param.XTempLocation = Motors.current_x_pos
                        param.YTempLocation = Motors.current_y_pos
                        if param.RunningGcode.commandValue == 28:
                            if param.V_H_Buff:
                                param.ArcAngle = param.RunningGcode.xValue * 360
                                param.RunningGcode.zValue = param.ArcAngle / param.FlangeCircumference
                                param.ZCurrentLocation += param.RunningGcode.zValue
                                param.XCurrentLocation = param.XTempLocation
                            else:
                                param.XCurrentLocation = param.XTempLocation + param.RunningGcode.xValue
                            param.YCurrentLocation = param.YTempLocation + param.RunningGcode.yValue
                        else:
                            param.XCurrentLocation = param.XTempLocation + param.RunningGcode.xValue
                            param.YCurrentLocation = param.YTempLocation + param.RunningGcode.yValue
                        param.Current_state["positions"]["XCurrentLocation"] = param.RunningGcode.xValue
                        param.Current_state["positions"]["YCurrentLocation"] = param.RunningGcode.yValue
                        param.Current_state["positions"]["ZCurrentLocation"] = param.ZCurrentLocation
                        param.Current_state["charfile"]["ChareIndex"] = param.ChareIndex
                        Inial.save_runtime_state(param.Current_state)
                        Motors.move_motor(param.XCurrentLocation, param.YCurrentLocation, param.ZCurrentLocation)

                        print(param.XCurrentLocation, param.YCurrentLocation, param.ZCurrentLocation)
                        if str(param.OrderLine[param.ChareIndex]) == ' ' and param.ChareIndex < len(param.OrderLine):  # Handle newlines
                            param.ChareIndex += 1
                        else:
                            if param.StartPauseStop_Buff == 3:
                                param.StartPauseStop_Buff = 1
                    else:
                        param.StartPauseStop_Buff = 0
                        self.ui_instance.ui.label_37.setText(str(""))
                        g_code_control.end_line()
                        #Motors.move_motor(param.XHomeLocation,param.YHomeLocation,0)
                        self.ui_instance.SWHome()
                        param.XCurrentLocation = 0
                        param.yCurrentLocation = 0
                        param.ZCurrentLocation = 0
                        self.ui_instance.ui.tabWidget.setEnabled(True)
                        self.ui_instance.ui.pushButton_4.setEnabled(False)
                        self.ui_instance.ui.pushButton_5.setEnabled(False)



class ModernUI(QMainWindow):
    def __init__(self):
        super().__init__()
        Inial.LoadSetting(0)
        self.main_win = QMainWindow()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self.main_win)
        ####################################INIT SETTINGS##################################
        self.ui.horizontalSlider.valueChanged.connect(self.FeedSpeedSpinerFun)
        self.ui.horizontalSlider.setValue(int(param.Feed_Speed))
        self.ui.horizontalSlider_2.valueChanged.connect(self.WriteSpeedSpinerFun)
        self.ui.horizontalSlider_2.setValue(int(param.Write_Speed))
        self.ui.horizontalSlider_3.valueChanged.connect(self.RoutatSpeedSpinerFun)
        self.ui.horizontalSlider_3.setValue(int(param.R_Speed))
        self.ui.horizontalSlider_4.valueChanged.connect(self.RWritSpeedSpinerFun)
        self.ui.horizontalSlider_4.setValue(int(param.W_R_Speed))
        self.ui.horizontalSlider_5.valueChanged.connect(self.RWritAccSpinerFun)
        self.ui.horizontalSlider_5.setValue(int(param.W_R_Acc))
        self.ui.horizontalSlider_6.valueChanged.connect(self.WriteAccSpinerFun)
        self.ui.horizontalSlider_6.setValue(int(param.Feed_Acc))
        self.ui.horizontalSlider_7.valueChanged.connect(self.RoutatAccSpinerFun)
        self.ui.horizontalSlider_7.setValue(int(param.R_Acc))
        self.ui.horizontalSlider_8.valueChanged.connect(self.FeedAccSpinerFun)
        self.ui.horizontalSlider_8.setValue(int(param.Feed_Acc))
        self.ui.horizontalSlider_9.valueChanged.connect(self.PinDutyChenge)
        self.ui.horizontalSlider_9.setValue(int(param.Pin_duty))
        self.ui.doubleSpinBox_6.valueChanged.connect(self.RCoordenatShiftChange)
        self.ui.doubleSpinBox_6.setValue(param.R_Coordinat_Shift)
        self.ui.doubleSpinBox_7.setValue(param.X_Coordinat)
        self.ui.doubleSpinBox_8.setValue(param.Y_Coordinat)
        self.ui.doubleSpinBox_9.setValue(param.R_Coordinat)
        self.ui.doubleSpinBox_10.setValue(param.Char_Space)
        self.ui.doubleSpinBox_11.setValue(param.Word_Space)
        self.ui.doubleSpinBox_12.setValue(param.Line_Space)
        self.ui.doubleSpinBox_13.valueChanged.connect(self.ChareTimeChenge)
        self.ui.doubleSpinBox_13.setValue(param.ChareTime)
        self.ui.doubleSpinBox_14.valueChanged.connect(self.XShift)
        self.ui.doubleSpinBox_14.setValue(param.ChareTime)
        self.ui.doubleSpinBox_15.valueChanged.connect(self.XShift)
        self.ui.doubleSpinBox_15.setValue(param.ChareTime)
        self.ui.spinBox_2.valueChanged.connect(self.XLengthChange)
        self.ui.spinBox_2.setValue(int(param.X_Length))
        self.ui.spinBox_3.valueChanged.connect(self.YLengthChange)
        self.ui.spinBox_3.setValue(int(param.Y_Length))
        self.ui.checkBox.clicked.connect(self.TestPen)



        ##########Initial ###########
        self.ui.pushButton_3.clicked.connect(self.StartWriting)
        self.ui.pushButton_4.clicked.connect(self.PauseWriting)
        self.ui.pushButton_5.clicked.connect(self.StopWriting)
        self.ui.actionLoad_Setting.triggered.connect(self.LoadSettingFile)
        self.ui.actionLoad.triggered.connect(self.LoadOldWorkOrder)
        self.ui.actionSave.triggered.connect(self.SaveCurrentWorkOrder)
        self.ui.textEdit.textChanged.connect(self.OrderLineTextChange)
        self.ui.doubleSpinBox_10.valueChanged.connect(self.CharSpaceChenge)
        self.ui.doubleSpinBox_11.valueChanged.connect(self.WordSpaceChenge)
        self.ui.doubleSpinBox_12.valueChanged.connect(self.LineSpaceChenge)
        self.ui.spinBox.valueChanged.connect(self.ChareSizeChenge)
        self.ui.checkBox_2.clicked.connect(self.V_H_Status)
        self.ui.lineEdit.textChanged.connect(self.DiameterChnged)
        self.ui.lineEdit.setValidator(QDoubleValidator(0.0, 500.00, 2))
        self.ui.doubleSpinBox_6.valueChanged.connect(self.RCoordenatShiftChange)
        self.ui.doubleSpinBox_7.valueChanged.connect(self.XCoordenatChange)
        self.ui.doubleSpinBox_8.valueChanged.connect(self.YCoordenatChange)
        self.ui.doubleSpinBox_9.valueChanged.connect(self.RCoordenattChange)

    def OrderLineTextChange(self):
        param.OrderLine = self.ui.textEdit.toPlainText()

    def show(self):
        self.main_win.show()

    def TestPen(self):
        Pen.pen_duty(param.Pin_duty)
        Pen.pen_control(self.ui.checkBox.isChecked())

    def FeedSpeedSpinerFun(self):
        param.Feed_Speed = self.ui.horizontalSlider.value()
        self.ui.label_2.setText(str(self.ui.horizontalSlider.value()))

    def FeedAccSpinerFun(self):
        param.Feed_Acc = self.ui.horizontalSlider_8.value()
        self.ui.label_47.setText(str(self.ui.horizontalSlider_8.value()))

    def WriteSpeedSpinerFun(self):
        param.Write_Speed = self.ui.horizontalSlider_2.value()
        self.ui.label_5.setText(str(self.ui.horizontalSlider_2.value()))

    def WriteAccSpinerFun(self):
        param.Write_Acc = self.ui.horizontalSlider_6.value()
        self.ui.label_48.setText(str(self.ui.horizontalSlider_6.value()))

    def RoutatSpeedSpinerFun(self):
        param.R_Speed = self.ui.horizontalSlider_3.value()
        self.ui.label_6.setText(str(self.ui.horizontalSlider_3.value()))

    def RoutatAccSpinerFun(self):
        param.R_Acc = self.ui.horizontalSlider_7.value()
        self.ui.label_49.setText(str(self.ui.horizontalSlider_7.value()))

    def RWritSpeedSpinerFun(self):
        param.W_R_Speed = self.ui.horizontalSlider_4.value()
        self.ui.label_10.setText(str(self.ui.horizontalSlider_4.value()))

    def RWritAccSpinerFun(self):
        param.W_R_Acc = self.ui.horizontalSlider_5.value()
        self.ui.label_50.setText(str(self.ui.horizontalSlider_5.value()))

    def CharSpaceChenge(self):
        param.Char_Space = self.ui.doubleSpinBox_10.value()

    def WordSpaceChenge(self):
        param.Word_Space = self.ui.doubleSpinBox_11.value()

    def LineSpaceChenge(self):
        param.Line_Space = self.ui.doubleSpinBox_12.value()

    def ChareSizeChenge(self):
        param.ChareSize = self.ui.spinBox.value()

    def ChareTimeChenge(self):
        param.ChareTime = self.ui.doubleSpinBox_13.value()

    def V_H_Status(self):
        param.V_H_Buff = self.ui.checkBox_2.isChecked()
        self.SWHome()

    def PinDutyChenge(self):
        param.Pin_duty = self.ui.horizontalSlider_9.value()
        self.ui.label_8.setText(str(self.ui.horizontalSlider_9.value()))

    def RCoordenatShiftChange(self):
        param.R_Coordinat_Shift = self.ui.doubleSpinBox_6.value()

    def XShift(self):
        param.X_Coordinat_Shift = self.ui.doubleSpinBox_14.value()

    def YShift(self):
        param.Y_Coordinat_Shift = self.ui.doubleSpinBox_15.value()

    def XCoordenatChange(self):
        param.X_Coordinat = self.ui.doubleSpinBox_7.value()

    def YCoordenatChange(self):
        param.Y_Coordinat = self.ui.doubleSpinBox_8.value()

    def RCoordenattChange(self):
        param.R_Coordinat = self.ui.doubleSpinBox_9.value()

    def XLengthChange(self):
        param.X_Length = self.ui.spinBox_2.value()

    def YLengthChange(self):
        param.Y_Length = self.ui.spinBox_3.value()

    def DiameterChnged(self):
        if self.ui.lineEdit.text():
            param.FlangeRedias = float(self.ui.lineEdit.text())
            param.FlangeCircumference = param.FlangeRedias * math.pi

    def LoadOldWorkOrder(self):
        param.WorkOrderFilePath, _ = QFileDialog.getOpenFileName(
            caption="Import Order File",  # Title of the dialog
            directory=os.path.join(BASE_DIR, "WorkOrder"),  # Default directory (empty string for default)
            filter="json Files (*.json)"  # File type filters
        )
        if param.WorkOrderFilePath:
            LastStat = Inial.load_Work_File(param.WorkOrderFilePath)
            Inial.load_Order_File(LastStat)
            self.ui.textEdit.setPlainText(param.OrderLine)
            self.ui.horizontalSlider.setValue(int(param.Feed_Speed))
            self.ui.horizontalSlider_2.setValue(int(param.Write_Speed))
            self.ui.horizontalSlider_3.setValue(int(param.R_Speed))
            self.ui.horizontalSlider_4.setValue(int(param.W_R_Speed))
            self.ui.horizontalSlider_5.setValue(int(param.W_R_Acc))
            self.ui.horizontalSlider_6.setValue(int(param.Write_Acc))
            self.ui.horizontalSlider_7.setValue(int(param.R_Acc))
            self.ui.horizontalSlider_8.setValue(int(param.Feed_Acc))
            self.ui.horizontalSlider_9.setValue(int(param.Pin_duty))
            self.ui.doubleSpinBox_10.setValue(param.Char_Space)
            self.ui.doubleSpinBox_11.setValue(param.Word_Space)
            self.ui.doubleSpinBox_12.setValue(param.Line_Space)
            self.ui.spinBox.setValue(int(param.ChareSize))
            self.ui.checkBox_2.setEnabled(bool(param.V_H_Buff))
            self.ui.lineEdit.setText(str(param.FlangeRedias))
            self.ui.doubleSpinBox_6.setValue(param.R_Coordinat_Shift)
            self.ui.doubleSpinBox_7.setValue(param.X_Coordinat)
            self.ui.doubleSpinBox_8.setValue(param.Y_Coordinat)
            self.ui.doubleSpinBox_9.setValue(param.R_Coordinat)
            self.ui.doubleSpinBox_14.setValue(param.X_Coordinat_Shift)
            self.ui.doubleSpinBox_15.setValue(param.Y_Coordinat_Shift)
            self.ui.spinBox_2.setValue(int(param.X_Length))
            self.ui.spinBox_3.setValue(int(param.Y_Length))

    def SaveCurrentWorkOrder(self):

        param.Current_state = {
            "charfile": {
                "ChareIndex": 0,
                "LineIndex": 0,
                "Line": str(param.OrderLine),
                "CharSize": param.ChareSize,
                "ChFileLocation": "",
                "LineCounter": 0,
                "V_H_Buff": param.V_H_Buff,
                "FlangeRedias": param.FlangeRedias,
                "FlangeCircumference": param.FlangeCircumference
            },
            "settings": {
                "Feed_Speed": param.Feed_Speed,
                "Write_Speed": param.Write_Speed,
                "R_Speed": param.R_Speed,
                "W_R_Speed": param.W_R_Speed,
                "Feed_Acc": param.Feed_Acc,
                "Write_Acc": param.Write_Acc,
                "R_Acc": param.R_Acc,
                "W_R_Acc": param.W_R_Acc,
                "X_Coordinat": param.X_Coordinat,
                "Y_Coordinat": param.Y_Coordinat,
                "R_Coordinat": param.R_Coordinat,
                "Char_Space": param.Char_Space,
                "Word_Space": param.Word_Space,
                "Line_Space": param.Line_Space,
                "Pin_duty": param.Pin_duty
            },
            "Coordinat": {
                "X_Coordinat": param.X_Coordinat,
                "Y_Coordinat": param.Y_Coordinat,
                "R_Coordinat": param.R_Coordinat,
                "X_Coordinat_Shift": param.X_Coordinat_Shift,
                "Y_Coordinat_Shift": param.Y_Coordinat_Shift,
                "R_Coordinat_Shift": param.R_Coordinat_Shift,
                "X_Length": param.X_Length,
                "Y_Length": param.Y_Length
            },
            "positions": {
                "XCurrentLocation": 0,
                "YCurrentLocation": 0,
                "ZCurrentLocation": 0
            }
        }
        Inial.save_Work_File(param.Current_state)

    def LoadSettingFile(self):
        Inial.LoadSetting(1)
        self.ui.textEdit.setPlainText(param.OrderLine)
        self.ui.horizontalSlider.setValue(int(param.Feed_Speed))
        self.ui.horizontalSlider_2.setValue(int(param.Write_Speed))
        self.ui.horizontalSlider_3.setValue(int(param.R_Speed))
        self.ui.horizontalSlider_4.setValue(int(param.W_R_Speed))
        self.ui.horizontalSlider_5.setValue(int(param.W_R_Acc))
        self.ui.horizontalSlider_6.setValue(int(param.Write_Acc))
        self.ui.horizontalSlider_7.setValue(int(param.R_Acc))
        self.ui.horizontalSlider_8.setValue(int(param.Feed_Acc))
        self.ui.horizontalSlider_9.setValue(int(param.Pin_duty))
        self.ui.doubleSpinBox_10.setValue(param.Char_Space)
        self.ui.doubleSpinBox_11.setValue(param.Word_Space)
        self.ui.doubleSpinBox_12.setValue(param.Line_Space)
        self.ui.spinBox.setValue(int(param.ChareSize))
        self.ui.checkBox_2.setEnabled(bool(param.V_H_Buff))
        self.ui.lineEdit.setText(str(param.FlangeRedias))
        self.ui.doubleSpinBox_6.setValue(param.R_Coordinat_Shift)
        self.ui.doubleSpinBox_7.setValue(param.X_Coordinat)
        self.ui.doubleSpinBox_8.setValue(param.Y_Coordinat)
        self.ui.doubleSpinBox_9.setValue(param.R_Coordinat)
        self.ui.doubleSpinBox_14.setValue(param.X_Coordinat_Shift)
        self.ui.doubleSpinBox_15.setValue(param.Y_Coordinat_Shift)
        self.ui.spinBox_2.setValue(int(param.X_Length))
        self.ui.spinBox_3.setValue(int(param.Y_Length))

    def StartWriting(self):

        param.OrderLine = self.ui.textEdit.toPlainText()
        msg = mssg()
        if param.OrderLine == "":
            msg.show_error_message("Empty Text order", "The text box is empty\nplease Enter text First")
            return 0
        elif param.StartPauseStop_Buff == 0:
            param.ChareIndex = 0
            param.LineIndex = 1
            param.ChareSize = self.ui.spinBox.value()
            param.ChFilePath = ""
            param.Current_state = {
                "charfile": {
                    "ChareIndex": param.ChareIndex,
                    "LineIndex": param.LineIndex,
                    "Line": str(param.OrderLine),
                    "CharSize": param.ChareSize,
                    "ChFileLocation": param.ChFilePath,
                    "LineCounter": param.FileLinesCounter,
                    "V_H_Buff": param.V_H_Buff,
                    "FlangeRedias": param.FlangeRedias,
                    "FlangeCircumference": param.FlangeCircumference
                },
                "settings": {
                    "Feed_Speed": param.Feed_Speed,
                    "Write_Speed": param.Write_Speed,
                    "R_Speed": param.R_Speed,
                    "W_R_Speed": param.W_R_Speed,
                    "Feed_Acc": param.Feed_Acc,
                    "Write_Acc": param.Write_Acc,
                    "R_Acc": param.R_Acc,
                    "W_R_Acc": param.W_R_Acc,
                    "Char_Space": param.Char_Space,
                    "Word_Space": param.Word_Space,
                    "Line_Space": param.Line_Space,
                    "Pin_duty": param.Pin_duty
                },
                "Coordinat": {
                    "X_Coordinat": param.X_Coordinat,
                    "Y_Coordinat": param.Y_Coordinat,
                    "R_Coordinat": param.R_Coordinat,
                    "X_Coordinat_Shift": param.X_Coordinat_Shift,
                    "Y_Coordinat_Shift": param.Y_Coordinat_Shift,
                    "R_Coordinat_Shift": param.R_Coordinat_Shift,
                    "X_Length": param.X_Length,
                    "Y_Length": param.Y_Length
                },
                "positions": {
                    "XCurrentLocation": (param.XCurrentLocation - param.XHomeLocation),
                    "YCurrentLocation": (param.YCurrentLocation - param.YHomeLocation),
                    "ZCurrentLocation": (param.ZCurrentLocation - param.R_Coordinat_Shift - param.ZHomeLocation)
                }
            }
            Inial.save_runtime_state(param.Current_state)
            self.StartInitial()
            if param.V_H_Buff:
                if self.ui.lineEdit.text() == "":
                    msg.show_error_message("Empty Flange Diameter",
                                           "The Flange Diameter box is empty\nplease Enter Flange Diameter First")
                    return 0
            GcodeControl = GCC()
            param.RunningGcode = GCE.encode(GcodeControl.new_line())
            self.SWHome()
            self.WorkingHome(param.RunningGcode.xValue, param.RunningGcode.yValue)
            param.StartPauseStop_Buff = 3
        elif param.StartPauseStop_Buff == 2:
            param.StartPauseStop_Buff = 1
        self.ui.tabWidget.setEnabled(False)
        self.ui.pushButton_4.setEnabled(True)
        self.ui.pushButton_5.setEnabled(True)

    def PauseWriting(self):
        while param.StartPauseStop_Buff !=2:
            param.StartPauseStop_Buff = 2
            time.sleep(0.5)
        self.ui.tabWidget.setEnabled(True)
        self.ui.pushButton_4.setEnabled(False)
        self.ui.pushButton_5.setEnabled(False)

    def StopWriting(self):
        while param.StartPauseStop_Buff != 0:
            param.StartPauseStop_Buff = 0
            time.sleep(0.5)
        self.ui.tabWidget.setEnabled(True)
        self.ui.pushButton_4.setEnabled(False)
        self.ui.pushButton_5.setEnabled(False)

    def StartInitial(self):
        # Open the parallel port
        Motors.head_step_accurcy = param.X_Coordinat
        Motors.axe_step_accurcy = param.Y_Coordinat
        Motors.set_speed('X', param.Feed_Speed)
        Motors.set_speed('Y', param.Feed_Speed)
        Motors.set_speed('Z', param.R_Speed)
        Motors.set_accelration('X', param.Feed_Acc)
        Motors.set_accelration('Y', param.Feed_Acc)
        Motors.set_accelration('Z', param.R_Acc)
        Motors.motor_en_des(True,'X')
        Motors.motor_en_des(True, 'Y')
        Motors.motor_en_des(True, 'Z')
        Pen.pen_duty(param.Pin_duty)
        self.SWHome()


    def SWHome(self):
        print("Homed")
        GcodeControl = GCC()
        param.RunningGcode = GCE.encode(GcodeControl.new_line())
        self.WorkingHome(param.RunningGcode.xValue, param.RunningGcode.yValue)
        #XPos = 0
        #YPos = 0
        #while not (SwitchStatus.x_switch_signal() and SwitchStatus.y_switch_signal()):
            #XPos += (not SwitchStatus.x_switch_signal()*100)
            #YPos += (not SwitchStatus.y_switch_signal()*100)
            #Motors.move_motor(XPos, YPos, 0)
        #param.XHomeLocation = Motors.current_x_pos/param.X_Coordinat
        #param.YHomeLocation = Motors.current_y_pos/param.Y_Coordinat
        #param.ZHomeLocation = Motors.current_z_pos/param.R_Coordinat




    def WorkingHome(self, x_pos, y_pos):

        param.XTempLocation = param.XHomeLocation + x_pos + param.X_Coordinat_Shift
        param.YTempLocation = param.YHomeLocation + y_pos + param.Y_Coordinat_Shift
        param.ZTempLocation = 0
        if param.V_H_Buff:
            param.ZTempLocation = param.ZHomeLocation + param.R_Coordinat_Shift
        Motors.move_motor(param.XTempLocation, param.YTempLocation, param.ZTempLocation)

    def RunTest(self):
        self.SWHome()
        self.ui.label_33.setText("Testing X Motor")
        param.XTempLocation = param.XHomeLocation + param.X_Coordinat_Shift - param.X_Length
        Motors.move_motor(param.XTempLocation, param.YHomeLocation, param.ZHomeLocation)
        Motors.move_motor(param.XHomeLocation, param.YHomeLocation, param.ZHomeLocation)
        self.ui.label_33.setText("Testing X Motor done")
        self.ui.label_34.setText("Testing Y Motor")
        param.YTempLocation = param.YHomeLocation + param.Y_Coordinat_Shift - param.Y_Length
        Motors.move_motor(param.XHomeLocation, param.YTempLocation, param.ZHomeLocation)
        Motors.move_motor(param.XHomeLocation, param.YHomeLocation, param.ZHomeLocation)
        self.ui.label_34.setText("Testing Y Motor done")
        self.ui.label_35.setText("Testing R Motor")
        param.ZTempLocation = param.ZHomeLocation + param.R_Coordinat_Shift + 360
        Motors.move_motor(param.XHomeLocation, param.YHomeLocation, param.ZTempLocation)
        Motors.move_motor(param.XHomeLocation, param.YHomeLocation, param.ZHomeLocation)
        self.ui.label_35.setText("Testing R Motor done")
        self.ui.label_36.setText("Testing Pen")
        Pen.pen_control(True)
        time.sleep(5)
        Pen.pen_control(False)
        self.ui.label_36.setText("Testing Pen done")





# Main function
if __name__ == "__main__":
    # Start the application
    app = QApplication(sys.argv)
    main_win = ModernUI()
    main_win.show()
    View = ViewCoordinators(main_win)
    controller = Controller(main_win)
    controller.start()
    View.start()
    main_win.StartInitial()
    #main_win.RunTest()
    sys.exit(app.exec_())
