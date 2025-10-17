from Parametrs import work_order_instance as param
if param.RunningGcode.commandValue == 28:
    if param.V_H_Buff:
        param.ArcAngle = param.RunningGcode.xValue * 360
        param.RunningGcode.zValue = param.ArcAngle / param.FlangeCircumference
        param.ZCurrentLocation += param.ArcAngle
        param.RunningGcode.xValue = 0 - param.XCurrentLocation
        param.XCurrentLocation = -1 * param.RunningGcode.xValue
    else:
        param.RunningGcode.xValue -= param.XCurrentLocation
        param.XCurrentLocation += param.RunningGcode.xValue
    param.RunningGcode.yValue = 0 - param.YCurrentLocation
    param.YCurrentLocation = -1 * param.RunningGcode.yValue
else:
    param.RunningGcode.xValue -= param.XCurrentLocation
    param.RunningGcode.yValue -= param.YCurrentLocation
    param.XCurrentLocation += param.RunningGcode.xValue
    param.YCurrentLocation += param.RunningGcode.yValue
param.Current_state["positions"]["X_Current_Pos"] = param.XCurrentLocation
param.Current_state["positions"]["Y_Current_Pos"] = param.YCurrentLocation
param.Current_state["positions"]["Z_Current_Pos"] = param.ZCurrentLocation
param.Current_state["charfile"]["LineIndex"] = param.LineIndex
Inial.save_runtime_state(param.Current_state)
Motors.move_motor(param.RunningGcode.xValue, param.RunningGcode.yValue, param.RunningGcode.zValue)
param.FileLinesCounter += 1
param.Current_state["charfile"]["LineCounter"] = param.FileLinesCounter
print(param.Current_state)
Inial.save_runtime_state(param.Current_state)
if param.StartPauseStop_Buff != 1:
    break
time.sleep(param.ChareTime)
param.FileLinesCounter = 0
param.ChareIndex += 1
param.StartPauseStop_Buff = 3