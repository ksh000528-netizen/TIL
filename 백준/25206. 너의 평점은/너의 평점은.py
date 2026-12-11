# 전공 평점 계산기

Grade_Std = {"A+" : 4.5, "A0" : 4.0, "B+" : 3.5, "B0" : 3.0, "C+" : 2.5, "C0" : 2.0, "D+" : 1.5, "D0" : 1.0, "F" : 0, "P" : 0}
Sum = 0
Unit = 0
Pass = 0

for _ in range(20):
    Empty = 0
    Dot = 0
    Grade = ""
    Unit2 = 0
    Subject = input()
    for i in range(len(Subject)):
        if Empty == 0:
            if Subject[i] == " ":
                Empty += 1
        elif Empty == 1:
            if Subject[i] == ".":
                Dot += 1
            if Dot == 0:
                Unit += int(Subject[i])
                Unit2 = int(Subject[i])
            if Subject[i] == " ":
                Empty += 1
        elif Empty == 2:
            if Subject[i] != 'P' :
                Grade += Subject[i]
            else:
                Grade = "P"
                Pass += 1
                Unit -= Unit2
                Unit2 = 0
    Sum += Grade_Std[Grade] * Unit2

print(round(Sum/Unit, 6))
