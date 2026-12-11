# 45분 일찍 알람 설정하기
# 입력 예시 : 10(시간) 10(분)
# 출력 예시 : 9 25

Current_Hour, Current_Minute = map(int, input().split())
Minus = 45
Sub_Minus = 0

while Minus > 0:
    if Current_Minute - Minus > 0:
        Current_Minute -= Minus
        Minus = 0
    elif Current_Minute - Minus < 0:
        Minus = Minus - (Current_Minute+1)
        Current_Hour -= 1
        Current_Minute = 59
        if Current_Hour < 0:
            Current_Hour = 23
    elif Current_Minute - Minus == 0:
        Current_Minute = 0
        Minus = 0

print(Current_Hour, Current_Minute)
