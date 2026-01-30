import random
import so1602a
from machine import Pin,ADC,UART,I2C,PWM
import time
import utime
import sys
import machine
import math
SOFT_VERSION = "1.00" 
DebugMode = True
#液晶表示関連変数
LCDRefreshFlg = False
lcd = so1602a.LCD(0, 4, 5, 0x3D)
LCDMessage = u""
PERIODIC_CYCLE_MS = 100 #定周期サイクル(ms)
#ピンアサイン
PIN_RPWM = 10 # 右回転用PWM (RPWM) 
PIN_LPWM = 11 # 左回転用PWM (LPWM)
PIN_R_EN = 12 # 右回転有効化 (R_EN)
PIN_L_EN = 13 # 左回転有効化 (L_EN)

# --- 設定: 動作パラメータ ---
PWM_FREQ = 1000      # PWM周波数 (Hz)
SPEED_DUTY = 32768   # モーター速度 (0〜65535) 
r_en = Pin(PIN_R_EN, Pin.OUT)
l_en = Pin(PIN_L_EN, Pin.OUT)
# PWMピンの設定
rpwm = PWM(Pin(PIN_RPWM))
lpwm = PWM(Pin(PIN_LPWM))
rpwm.freq(PWM_FREQ)
lpwm.freq(PWM_FREQ)
# ドライバーを有効化 (ENピンをHighにする)
r_en.value(1)
l_en.value(1)

ErrorCode = 0
Step = 0 

# 液晶----------------------------------------------------------
#液晶起動時表示
def LCDBootDisplay():
    global lcd
    lcd.on()
    lcd.home()  
    lcd.write(0, f"エージングこうぐ")
    lcd.write(1, f"ver.{SOFT_VERSION}")
    

#液晶画面更新
def RefreshLCD():
    global LCDRefreshFlg,ErrorCode,Step,LCDMessage
    if LCDRefreshFlg == True:
        lcd.on()
        lcd.home()
        if ErrorCode == 0:
            if Step == 0:
                LCDMessage = "てすと"
        else:
            ErrorMsg = ""
            if ErrorCode == 1:
                ErrorMsg = "エラーメッセージ"        
            LCDMessage = "E" + str(ErrorCode) + ":" + ErrorMsg

        lcd.write(0, LCDMessage)
        LCDRefreshFlg = False

# モーター制御----------------------------------------------------------
def motor_cw():
    """正転 (Clockwise)"""
    rpwm.duty_u16(SPEED_DUTY) # RPWMに信号を入れる
    lpwm.duty_u16(0)          # LPWMは止める

def motor_ccw():
    """逆転 (Counter-Clockwise)"""
    rpwm.duty_u16(0)          # RPWMは止める
    lpwm.duty_u16(SPEED_DUTY) # LPWMに信号を入れる

def motor_stop():
    """停止 (Stop)"""
    rpwm.duty_u16(0)
    lpwm.duty_u16(0)

#定周期タスク
def task1(timer):
    global Step,DebugMode
    global ErrorCode
    global LCDRefreshFlg,PERIODIC_CYCLE_MS
    taskCnt = 0
    try:
        LastStep = Step
        if taskCnt == 1:
            RefreshLCD()
        elif taskCnt >= PERIODIC_CYCLE_MS:
            taskCnt = 0
        
    except Exception as e:
        if DebugMode:
            print(f"task1 error: {e}")
    taskCnt += 1


LCDBootDisplay()
time.sleep(1) #モードをユーザーに認識させる時間

tim = machine.Timer(-1)
tim.init(period=PERIODIC_CYCLE_MS, mode=machine.Timer.PERIODIC, callback=task1) #定周期タスク開�?

try:
    while True:
        # 1. 正転 (1秒)
        print("正転 (CW)")
        motor_cw()
        time.sleep(1)

        # 【安全対策】正転からいきなり逆転するとギアや電源に負荷がかかるため、
        # 一瞬だけ停止を入れるのが理想的です。不要ならコメントアウトしてください。
        # motor_stop()
        # time.sleep(0.1) 

        # 2. 逆転 (1秒)
        print("逆転 (CCW)")
        motor_ccw()
        time.sleep(1)

        # 3. 停止 (1秒)
        print("停止 (Stop)")
        motor_stop()
        time.sleep(1)

except KeyboardInterrupt:
    # Ctrl+C で止めた時に安全に停止する処理
    print("プログラム終了")
    motor_stop()
    r_en.value(0)
    l_en.value(0)
