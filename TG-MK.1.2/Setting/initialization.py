# Initialization/initialization.py

import os
import json
import sys
from PyQt5.QtWidgets import QFileDialog, QMessageBox
from MessageBox import MessageBox as msg
from Parametrs.core import work_order_instance as param  # Import the singleton instance
from Setting.Setting import LastSetting  # Import the Setting module

class Initialization:
    @staticmethod
    def initialize_settings():
        """
        Load settings using the Setting.LastSetting function and assign them to the WorkOrder instance.
        """
        try:
            (
                param.Feed_Speed, param.Write_Speed, param.R_Speed, param.W_R_Speed,
                param.Feed_Acc, param.Write_Acc, param.R_Acc, param.W_R_Acc,
                param.Pin_duty,
                param.X_Coordinat, param.Y_Coordinat, param.R_Coordinat,
                param.X_Coordinat_Shift, param.Y_Coordinat_Shift, param.R_Coordinat_Shift,
                param.Char_Space, param.Word_Space, param.Line_Space,param.ChareTime,
                param.X_Length, param.Y_Length
            ) = LastSetting()

            print("Settings initialized successfully!")
        except Exception as e:
            print(f"Error initializing settings: {e}")
            sys.exit(1)

    @staticmethod
    def load_runtime_state():
        if os.path.exists(param.runTimeFilePath):
            with open(param.runTimeFilePath, "r") as file:
                state = json.load(file)
                print("Runtime state loaded.")
                return state
        else:
            print("Runtime state file not found. Using default state.")
            return ""

    @staticmethod
    def load_Work_File(filePath):
        if os.path.exists(filePath):
            with open(filePath, "r") as file:
                state = json.load(file)
                print("Work file loaded.")
                return state
        else:
            print("Work file not found. Using default state.")
            return ""

    @staticmethod
    def load_Order_File(LastStat):
        # Update WorkOrder instance variables
        param.Feed_Speed = LastStat["settings"]["Feed_Speed"]
        param.Write_Speed = LastStat["settings"]["Write_Speed"]
        param.R_Speed = LastStat["settings"]["R_Speed"]
        param.W_R_Speed = LastStat["settings"]["W_R_Speed"]
        param.Feed_Acc = LastStat["settings"]["Feed_Acc"]
        param.Write_Acc = LastStat["settings"]["Write_Acc"]
        param.R_Acc = LastStat["settings"]["R_Acc"]
        param.W_R_Acc = LastStat["settings"]["W_R_Acc"]
        param.X_Coordinat = LastStat["Coordinat"]["X_Coordinat"]
        param.Y_Coordinat = LastStat["Coordinat"]["Y_Coordinat"]
        param.R_Coordinat = LastStat["Coordinat"]["R_Coordinat"]
        param.X_Coordinat_Shift = LastStat["Coordinat"]["X_Coordinat_Shift"]
        param.Y_Coordinat_Shift = LastStat["Coordinat"]["Y_Coordinat_Shift"]
        param.R_Coordinat_Shift = LastStat["Coordinat"]["R_Coordinat_Shift"]
        param.Char_Space = LastStat["settings"]["Char_Space"]
        param.Word_Space = LastStat["settings"]["Word_Space"]
        param.Line_Space = LastStat["settings"]["Line_Space"]
        param.Pin_duty = LastStat["settings"]["Pin_duty"]

        # Write Control
        param.ChareIndex = LastStat["charfile"]["ChareIndex"]
        param.LineIndex = LastStat["charfile"]["LineIndex"]
        param.ChareSize = LastStat["charfile"]["CharSize"]
        param.OrderLine = LastStat["charfile"]["Line"]
        param.ChFilePath = LastStat["charfile"]["ChFileLocation"]
        param.FileLinesCounter = LastStat["charfile"]["LineCounter"]
        param.V_H_Buff = LastStat["charfile"]["V_H_Buff"]
        param.FlangeRedias = LastStat["charfile"]["FlangeRedias"]
        param.FlangeCircumference = LastStat["charfile"]["FlangeCircumference"]

        # Coordenators Controles
        param.XCurrentLocation = LastStat["positions"]["XCurrentLocation"]
        param.YCurrentLocation = LastStat["positions"]["YCurrentLocation"]
        param.ZCurrentLocation = LastStat["positions"]["ZCurrentLocation"]


    @staticmethod
    def save_Work_File(state):
        SaveFilePath, _ = QFileDialog.getSaveFileName(
            caption="Save File",  # Title of the dialog
            directory="./WorkOrder/",  # Default directory (empty string for default)
            filter="json Files (*.json)"  # File type filters
        )

        if SaveFilePath:
            with open(SaveFilePath, "w") as file:
                json.dump(state, file, indent=6)
            print("Work state saved.")

    @staticmethod
    def save_runtime_state(state):
        with open(param.runTimeFilePath, "w") as file:
            json.dump(state, file, indent=4)
        print("Runtime state saved.")

    @staticmethod
    def remove_runtime_state():
        if os.path.exists(param.runTimeFilePath):
            os.remove(param.runTimeFilePath)
            print("Runtime state file removed.")
        else:
            print("No runtime state file to remove.")

    @staticmethod
    def LoadSetting(SettingMode):
        mssg = msg()
        if SettingMode == 0:
            LastStat = Initialization.load_runtime_state()
            if LastStat == "":
                Initialization.initialize_settings()
            else:
                replay = mssg.show_yes_no_message("Information",
                                                  "The program was stopped during operation.\n Do you want to continue from where you stopped?")
                if replay == QMessageBox.Yes:
                    Initialization.load_Order_File(LastStat)
                    param.RunningGcode.xValue = param.XHomeLocation + param.XCurrentLocation
                    param.RunningGcode.yValue = param.YHomeLocation + param.YCurrentLocation
                    param.RunningGcode.zValue = param.ZHomeLocation + param.ZCurrentLocation
                    param.StartPauseStop_Buff = 2
                else:
                    Initialization.initialize_settings()
                    param.RunningGcode.zValue = -1 * (param.ZHomeLocation + param.ZCurrentLocation)
        elif SettingMode == 1:
            Initialization.initialize_settings()


