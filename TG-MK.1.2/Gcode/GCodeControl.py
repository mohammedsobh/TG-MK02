import os
import time

from Parametrs.core import work_order_instance as param
from Setting import initialization as Inial
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
class GCodeControl:
    def __init__(self):
        # Initialize required instance variables
        self.received_txt = ""
        self.char_file_gline = ""

    def new_line(self):

        X_pos = param.X_Length

        if not param.V_H_Buff:
            param.ZCurrentLocation = param.ZTempLocation
        else:
            X_pos = param.X_Length/2
        if param.LineIndex < (param.Y_Length / ((int(param.ChareSize) + param.Line_Space) - 1)):
            lines = param.Y_Length-(param.LineIndex * (int(param.ChareSize) + param.Line_Space)) + (int(param.ChareSize) / 2)
            gline = f"G0 X{X_pos*-1} Y{lines*-1} Z{(param.ZCurrentLocation*-1)}"
            print(gline)
        else:
            print("Out of range\n(Error#2)")
            self.end_line()
            gline = None
        return gline

    def new_char(self, currentChar):
        gline = ""
        current_char = currentChar
        if current_char == ' ':  # Handle spaces
            gline = f"G28 X{param.Word_Space}"

        else:  # General character handling
            gline = self.process_character_file(currentChar)
        return gline

    def process_character_file(self, currentChar):
        time.sleep(param.ChareTime)
        current_char = currentChar
        if ('A' <= current_char <= 'Z') or ('0' <= current_char <= '9'):
            param.ChFilePath = os.path.join(BASE_DIR, "CharDB", f"{param.ChareSize}",f"{currentChar}.nc")
            #param.ChFilePath = f"CharDB/{param.ChareSize}/{currentChar}.nc"
        else:
            param.ChFilePath = os.path.join(BASE_DIR, "CharDB", f"{param.ChareSize}", f"{ord(currentChar)}.nc")
            #param.ChFilePath = f"CharDB/{param.ChareSize}/{ord(currentChar)}.nc"
        with open(param.ChFilePath, 'r') as reader:
            param.charFileGLine = reader.readline()
            param.FileLinesCounter += 1

        param.Current_state["charfile"]["ChFileLocation"] = str(param.ChFilePath)
        param.Current_state["charfile"]["LineCounter"] = param.FileLinesCounter
        print(param.Current_state)
        Inial.Initialization.save_runtime_state(param.Current_state)
        return param.charFileGLine

    def end_line(self):
        print("Ending line processing.")
        # Add any additional cleanup logic if needed.
        try:
            if os.path.isfile(param.runTimeFilePath):
                os.remove(param.runTimeFilePath)
                print(f"File '{param.runTimeFilePath}' deleted successfully.")
            else:
                print(f"File '{param.runTimeFilePath}' does not exist.")
        except Exception as e:
            print(f"Error deleting file '{param.runTimeFilePath}': {e}")
if __name__ == "__main__":
    cnc = GCodeControl()
    cnc.new_line()