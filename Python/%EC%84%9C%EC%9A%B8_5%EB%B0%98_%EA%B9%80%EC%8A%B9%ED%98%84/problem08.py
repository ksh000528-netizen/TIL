############## 주의 ##############
# 입력을 받기위한 input 함수는 절대 사용하지 않습니다.
def find_common(list_a, list_b):
    pass
    # 여기에 코드를 작성하여 함수를 완성합니다.
    lst = [] * len(list_b)
    
    for i in range(len(list_a)):
        for j in range(len(list_b)):
            if list_a[i] == list_b[j]:
                lst.append(list_a[i])
    lst2 = [] * len(lst)
    for i in lst:
        if i != lst[len(lst)-1]:
            lst2.append(i)
    for i in lst:
        if i == lst[len(lst)-1]:
            lst2.append(i)
            break
    return lst2


    # for문을 통해 같은 두 리스트에서 같은 값을 lst에 구했고, lst 값 중 중복된
    # 값을 없애주는 for문을 돌려, 중복된 값 제거 후 리턴했습니다!


# 추가 테스트를 위한 코드 작성 가능
# 예) print(함수명(인자))

#####################################################
# 아래 코드를 삭제하는 경우 
# 모든 책임은 삭제한 본인에게 있습니다. 
############## 테스트 코드 삭제 금지 #################
print(find_common([1, 2, 3, 4, 5], [2, 4, 6, 4]))                      # [2, 4]
print(find_common(['apple', 'banana', 'cherry'], ['cherry', 'apple', 'grape']))  # ['apple', 'cherry']
#####################################################



# for i in matrix:
#         kk = matrix[what][0]
#         for j in i:
#             if j >= kk:
#                 kk = j
#         matrix_max[what] = [kk]
#         what += 1