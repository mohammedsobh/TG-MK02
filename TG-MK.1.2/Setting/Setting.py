# Default and Setting file paths
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DefultSettingFile = os.path.join(BASE_DIR, "Setting", "Default.ini")
SettingFile = ""


def LastSetting():


    with open(DefultSettingFile, "r") as file:
        first_line = file.readline().strip()
        LastSettingFileNumber = int(first_line.split("#")[0])
        SettingFile = os.path.join(BASE_DIR, "Setting", f"{LastSettingFileNumber}.ini") if LastSettingFileNumber > 0 else DefultSettingFile

    settings = []
    with open(SettingFile, "r") as file:
        lines = file.readlines()[1:]  # Skip the first line
        for line in lines:
            value = float(line.split("#")[0].strip())
            settings.append(value)

    return tuple(settings)
