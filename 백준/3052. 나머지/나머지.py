# 자연수를 M으로 나누고, 나머지가 다른 것이 몇개 있는지 출력하는 프로그램

Num_list = []

while True:
    try:
        Num = int(input())
        Num_list.append(Num)
    except:
        break

Value_list = [-1]
for Mod in range(len(Num_list)):
    flag = 0
    for Check in range(len(Value_list)):
        if Value_list[Check] == Num_list[Mod]%42:
            flag = 1
            break
    if flag == 0:
        Value_list.append(Num_list[Mod]%42)

print(len(Value_list)-1)
