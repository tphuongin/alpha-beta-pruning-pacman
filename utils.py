# Khoảng cách Manhattan để tính khoảng cách 
# khi mà chỉ có thể di chuyển lên xuống, trái phải, không có chéo
def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])