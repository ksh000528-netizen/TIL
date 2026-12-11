# 시작 시간(시간) (분)) 그리고 밑줄에 음식이 걸리는 시간(분)

Start_hour, Start_minute = map(int, input().split())
Cooking = int(input())

Start_minute = Start_minute + Cooking

while Start_minute > 59:
    Start_hour += 1
    Start_minute -= 60

while Start_hour > 23:
    Start_hour -= 24

print(f'{Start_hour} {Start_minute}')
