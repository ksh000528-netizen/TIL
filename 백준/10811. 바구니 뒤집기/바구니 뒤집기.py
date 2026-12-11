# N개의 바구니 1번부터 N번까지 번호가 순서대로 적혀져있는데, 역순으로 M번 만들고 최종 바구니 순번을 나열하자.

N, M = map(int, input().split())
N_list = []
for Num in range(1, N+1):
    N_list.append(Num)

for repeat in range(M):
    Empty = 0
    i, j = map(int, input().split())
    i -= 1
    N_list[i : j] = N_list[i : j][::-1]

print(*N_list)
