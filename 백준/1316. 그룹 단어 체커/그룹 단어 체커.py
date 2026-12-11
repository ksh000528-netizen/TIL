# 그룹단어 체커 프로그램 (*그룹단어 : 연속해서 나오지 않고, 원래 먼저 나왔던 단어가 나온 것)

N = int(input())
Word_list = [input() for _ in range(N)]

Count = 0

for i in range(N):
    flag = 0
    que = []
    for j in range(len(Word_list[i])):
         if len(que) == 0:
             que.append(Word_list[i][j])
         elif len(que) > 0:
             if Word_list[i][j] != que[len(que) - 1]:
                for k in range(len(que)):
                    if Word_list[i][j] == que[k]:
                        flag = 1
                if flag == 0:
                    que.append(Word_list[i][j])
             else:
                 if flag == 0:
                    que.append(Word_list[i][j])
    if len(Word_list[i]) == len(que):
        Count += 1

print(Count)

