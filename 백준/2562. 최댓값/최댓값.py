# 9개의 자연수 중 최댓값과 인덱스 찾기

Num_list = [input() for _ in range(9)]
Max = -21e8
Max_index = 0

for i in range(len(Num_list)):
    if int(Num_list[i]) >= Max:
        Max = int(Num_list[i])
        Max_index = i+1
print(Max)
print(Max_index)
