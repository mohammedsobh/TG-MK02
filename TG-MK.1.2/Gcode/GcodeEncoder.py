class CNCGCode:
    def __init__(self):
        self.command = None
        self.commandValue = 0
        self.xValue = 0
        self.yValue = 0
        self.zValue = 0



class GCodeEncoder:
    @staticmethod
    def encode(g_line: str) -> CNCGCode:
        g_code = CNCGCode()

        if not g_line.strip():
            return g_code

        if GCodeEncoder.find(g_line, 'M'):
            g_code.command = 'M'
            g_code.commandValue = GCodeEncoder.get_value(g_line, 'M')
        elif GCodeEncoder.find(g_line, 'G'):
            g_code.command = 'G'
            g_code.commandValue = GCodeEncoder.get_value(g_line, 'G')
        else:
            return g_code  # Default values are already set in the constructor

        # Parse other axis and speed values
        g_code.xValue = GCodeEncoder.get_value(g_line, 'X')
        g_code.yValue = GCodeEncoder.get_value(g_line, 'Y')
        g_code.zValue = GCodeEncoder.get_value(g_line, 'Z')

        return g_code

    @staticmethod
    def get_value(g_line: str, axis: str) -> float:
        i = g_line.find(axis)
        if i == -1:
            return 0  # Default value if axis is not found
        value_str = ""
        i += 1  # Move to the character after the axis
        while i < len(g_line):
            if g_line[i] in (' ', '!', '\n'):
                break
            value_str += g_line[i]
            i += 1
        return float(value_str) if value_str else 0

    @staticmethod
    def get_ch_value(g_line: str, char: str) -> str:
        i = g_line.find(char)
        if i != -1 and i + 1 < len(g_line):
            return g_line[i + 1]
        return ''

    @staticmethod
    def find(string: str, ch: str) -> bool:
        for i, c in enumerate(string):
            if c == ch:
                if i + 1 < len(string) and string[i + 1] in ('(', ')'):
                    break
                return True
        return False
