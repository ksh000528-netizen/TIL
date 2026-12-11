# M번 바구니의 공을 바꾸고 난 후에, 최종 바구니에 들어있는 공 번호 나열 프로그램

N, M = map(int, input().split())
N_list = [0] * N

for In in range(N):
    N_list[In] = In+1

Empty = 0
for m in range(M):
    i, j = map(int, input().split())
    Empty = N_list[i-1]
    N_list[i-1] = N_list[j-1]
    N_list[j-1] = Empty

print(*N_list)
