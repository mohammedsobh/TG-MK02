# my_library/core.py

class WorkOrder:
    def __init__(self):
        # WorkOrderFile
        self.WorkOrderFilePath = ""

        # Global Variables
        self.Feed_Speed = 0
        self.Write_Speed = 0
        self.R_Speed = 0
        self.W_R_Speed = 0
        self.Feed_Acc = 0
        self.Write_Acc = 0
        self.R_Acc = 0
        self.W_R_Acc = 0
        self.Pin_duty = 0

        self.X_Coordinat = 0
        self.Y_Coordinat = 0
        self.R_Coordinat = 0
        self.X_Coordinat_Shift = 0
        self.Y_Coordinat_Shift = 0
        self.R_Coordinat_Shift = 0
        self.Char_Space = 0.0
        self.Word_Space = 0.0
        self.Line_Space = 0.0
        self.X_Length = 0.0
        self.Y_Length = 0.0
        self.Current_state = {}

        # Write Control
        self.ChareIndex = 0
        self.LineIndex = 0
        self.StartPauseStop_Buff = 0
        self.ChareSize = 0.0
        self.ChareTime = 0.5
        self.V_H_Buff = False
        self.FlangeRedias = 0.0
        self.FlangeCircumference = 0.0
        self.OrderLine = ""
        self.ChFilePath = ""
        self.charFileGLine = ""
        self.FileLinesCounter = 0
        self.runTimeFilePath = "runtime_state.json"

        # Coordenators Controles
        self.RunningGcode = None  # Assuming GcodeEncoder.CNCGCode() is defined elsewhere
        self.XCurrentLocation = 0.0
        self.YCurrentLocation = 0.0
        self.ZCurrentLocation = 0.0
        self.XHomeLocation = 0.0
        self.YHomeLocation = 0.0
        self.ZHomeLocation = 0.0
        self.XTempLocation = 0.0
        self.YTempLocation = 0.0
        self.ZTempLocation = 0.0

    def set_parameter(self, name, value):
        if hasattr(self, name):
            setattr(self, name, value)
        else:
            raise AttributeError(f"{name} is not a valid parameter.")

    def get_parameter(self, name):
        if hasattr(self, name):
            return getattr(self, name)
        else:
            raise AttributeError(f"{name} is not a valid parameter.")

# Singleton instance to be used across different modules
work_order_instance = WorkOrder()