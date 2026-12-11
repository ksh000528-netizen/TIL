# X대학 M교수님은 프로그래밍 수업을 맡고 있다. 교실엔 학생이 30명이 있는데, 학생 명부엔 각 학생별로 1번부터 30번까지
# 출석 번호가 붙어있다. 교수님이 내준 특별 과제를 28명이 제출했는데, 그 중에서 제출 안 한 학생 2명의 출석 번호를 구해보자.

Student_list = [0] * 31

while True:
    try:
        A = int(input())
        Student_list[A] = 1
    except:
        break

for Find in range(1, len(Student_list)):
    if Student_list[Find] == 0:
        print(Find)
